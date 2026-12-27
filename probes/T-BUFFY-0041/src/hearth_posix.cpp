// hearth on the family's Debian side: the same surface as the Windows reference
// (server/basement_chat.cpp), carried by the stack that host already uses.
//
// What is the same, deliberately, byte for byte: every route, every refusal code, every refusal message,
// the history file's row shape, the upstream request body, the response headers (HSTS, nosniff,
// Referrer-Policy, the CSP that forbids third-party script) and the certificate identity. The certificate
// and its key are the files the Windows server exported (data/hearth-cert.pem, data/hearth-key.pem),
// so the phone that trusted 2e267a54… keeps trusting the same bytes.
//
// What is different, and only this: the transport is OpenSSL instead of Schannel, the outbound call is an
// OpenSSL client instead of WinHTTP, and there is no OS key container, no CurrentUser\My import and no
// root-store trust step, because a service never needs to install its own certificate into a store.
//
// The Windows binary stays as the reference implementation. It is not the service.
#include <arpa/inet.h>
#include <netdb.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <unistd.h>

#include <openssl/crypto.h>
#include <openssl/err.h>
#include <openssl/evp.h>
#include <openssl/pem.h>
#include <openssl/rand.h>
#include <openssl/sha.h>
#include <openssl/ssl.h>
#include <openssl/x509.h>
#include <openssl/x509v3.h>

#include <dirent.h>
#include <sqlite3.h>

#include <algorithm>
#include <atomic>
#include <cctype>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <fstream>
#include <functional>
#include <map>
#include <atomic>
#include <chrono>
#include <mutex>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#include <thread>

static const char* kName = "hearth";
static const char* kIdentitySchema = "hearth.identity/1";
static const char* kModel = "deepseek/deepseek-v4.1-flash-1017-free";
static const char* kUpstreamHost = "api.tokenrouter.com";
static const char* kUpstreamPath = "/v1/chat/completions";
static int g_upstream_port = 443;

static std::string g_web, g_data, g_secret, g_origin, g_address;
// The civilian contract the assistant is given, carried whole from the family registers (see
// deploy/build-contract.sh). It is sent as the system message on every request, and its digest is what
// /health reports, so the contract in force is a measured value rather than a claim.
static std::string g_contract;      // the path the service was started with
static std::string g_contract_text; // its bytes, carried whole as the system message
static std::string g_contract_sha256 = "absent";
static std::string g_fingerprint = "unavailable", g_blake3 = "unavailable", g_cert_file;
static bool g_selftest = false;
static SSL_CTX* g_tls = nullptr;
// Every POST to the chat endpoint, counted at the door: one submit that produces two requests is visible here
// whether or not the page shows it, and a refused request still counts because it was still a request.
static std::atomic<long> g_chats{0};
// A deploy staged during a turn is installed by the harness itself, after that turn's answer is stored. It is
// not a command a request may run: the service owns its lifecycle, the turn survives the restart, and the page
// follows the turn row rather than the connection (AP-FB-BC-002 Art. 2, 4.5).
static std::atomic<bool> g_redeploy{false};

// The answer being produced right now, for the page to read while the turn is still open. It carries text
// only: the store still keeps one final assistant row, so nothing here can become a second source of truth.
static std::mutex g_live_mutex;
static std::string g_live_text;
static bool g_live_open = false;
static unsigned long long g_live_seq = 0;

static void live_begin() {
    std::lock_guard<std::mutex> held(g_live_mutex);
    g_live_text.clear();
    g_live_open = true;
    ++g_live_seq;
}

static void live_append(const std::string& delta) {
    if (delta.empty()) return;
    std::lock_guard<std::mutex> held(g_live_mutex);
    if (g_live_text.size() < 200000) g_live_text += delta;
    ++g_live_seq;
}

static void live_end() {
    std::lock_guard<std::mutex> held(g_live_mutex);
    g_live_open = false;
    ++g_live_seq;
}

// ---------------------------------------------------------------- small utilities
static bool read_file(const std::string& path, std::string& into) {
    std::ifstream in(path, std::ios::binary);
    if (!in) return false;
    std::ostringstream bytes;
    bytes << in.rdbuf();
    into = bytes.str();
    return true;
}

static bool write_file(const std::string& path, const std::string& bytes) {
    std::ofstream out(path, std::ios::binary | std::ios::trunc);
    if (!out) return false;
    out.write(bytes.data(), static_cast<std::streamsize>(bytes.size()));
    return static_cast<bool>(out);
}

static void append_file(const std::string& path, const std::string& line) {
    std::ofstream out(path, std::ios::binary | std::ios::app);
    if (out) out.write(line.data(), static_cast<std::streamsize>(line.size()));
}

static bool file_present(const std::string& path) {
    struct stat info {};
    return stat(path.c_str(), &info) == 0 && S_ISREG(info.st_mode);
}

static std::string trim(const std::string& text) {
    size_t first = 0, last = text.size();
    while (first < last && isspace(static_cast<unsigned char>(text[first]))) ++first;
    while (last > first && isspace(static_cast<unsigned char>(text[last - 1]))) --last;
    return text.substr(first, last - first);
}

static std::string json_escape(const std::string& text) {
    std::string out;
    out.reserve(text.size() + 16);
    for (unsigned char c : text) {
        switch (c) {
            case '"': out += "\\\""; break;
            case '\\': out += "\\\\"; break;
            case '\n': out += "\\n"; break;
            case '\r': out += "\\r"; break;
            case '\t': out += "\\t"; break;
            default:
                if (c < 0x20) {
                    char buffer[8];
                    snprintf(buffer, sizeof(buffer), "\\u%04x", c);
                    out += buffer;
                } else {
                    out += static_cast<char>(c);
                }
        }
    }
    return out;
}

static std::string utc_iso() {
    time_t now = time(nullptr);
    struct tm parts {};
    gmtime_r(&now, &parts);
    char buffer[32];
    strftime(buffer, sizeof(buffer), "%Y-%m-%dT%H:%M:%SZ", &parts);
    return buffer;
}

static std::string utc_iso_at(time_t when) {
    struct tm parts {};
    gmtime_r(&when, &parts);
    char buffer[32];
    strftime(buffer, sizeof(buffer), "%Y-%m-%dT%H:%M:%SZ", &parts);
    return buffer;
}

static std::string utc_iso_offset(long seconds) { return utc_iso_at(time(nullptr) + seconds); }

static std::string json_error(const char* code, const std::string& detail) {
    return "{\"refused\":\"" + std::string(code) + "\",\"detail\":\"" + json_escape(detail) + "\"}";
}

// ---------------------------------------------------------------- json reading
// The same reader the reference uses: enough for the fields this surface reads, and it never invents a
// value. A field that is absent answers false rather than empty.
static size_t key_position(const std::string& document, const char* key, size_t from) {
    std::string needle = std::string("\"") + key + "\"";
    size_t at = document.find(needle, from);
    return at;
}

static bool read_json_string(const std::string& document, size_t at, std::string& out) {
    size_t colon = document.find(':', at);
    if (colon == std::string::npos) return false;
    size_t quote = document.find('"', colon + 1);
    if (quote == std::string::npos) return false;
    out.clear();
    for (size_t i = quote + 1; i < document.size(); ++i) {
        char c = document[i];
        if (c == '"') return true;
        if (c != '\\') { out += c; continue; }
        if (i + 1 >= document.size()) return false;
        char next = document[++i];
        switch (next) {
            case 'n': out += '\n'; break;
            case 'r': out += '\r'; break;
            case 't': out += '\t'; break;
            case 'b': out += '\b'; break;
            case 'f': out += '\f'; break;
            case 'u': {
                if (i + 4 >= document.size()) return false;
                unsigned code = static_cast<unsigned>(strtoul(document.substr(i + 1, 4).c_str(), nullptr, 16));
                i += 4;
                if (code < 0x80) {
                    out += static_cast<char>(code);
                } else if (code < 0x800) {
                    out += static_cast<char>(0xC0 | (code >> 6));
                    out += static_cast<char>(0x80 | (code & 0x3F));
                } else {
                    out += static_cast<char>(0xE0 | (code >> 12));
                    out += static_cast<char>(0x80 | ((code >> 6) & 0x3F));
                    out += static_cast<char>(0x80 | (code & 0x3F));
                }
                break;
            }
            default: out += next;
        }
    }
    return false;
}

static bool json_field(const std::string& document, const char* key, std::string& out, size_t from = 0) {
    size_t at = key_position(document, key, from);
    if (at == std::string::npos) return false;
    return read_json_string(document, at, out);
}

// An object value, returned with its braces. The bridge's origin is an object; the string reader stops at
// the opening brace, which is why a signed collab call used to be refused as origin-absent.
static bool json_object_field(const std::string& document, const char* key, std::string& out, size_t from = 0) {
    size_t at = key_position(document, key, from);
    if (at == std::string::npos) return false;
    at = document.find(':', at);
    if (at == std::string::npos) return false;
    ++at;
    while (at < document.size() && (document[at] == ' ' || document[at] == '\t' ||
                                    document[at] == '\n' || document[at] == '\r')) ++at;
    if (at >= document.size() || document[at] != '{') return false;
    size_t depth = 0;
    bool in_string = false, escape = false;
    for (size_t i = at; i < document.size(); ++i) {
        const char c = document[i];
        if (in_string) {
            if (escape) escape = false;
            else if (c == '\\') escape = true;
            else if (c == '"') in_string = false;
            continue;
        }
        if (c == '"') { in_string = true; continue; }
        if (c == '{') ++depth;
        else if (c == '}') {
            if (--depth == 0) { out = document.substr(at, i - at + 1); return true; }
        }
    }
    return false;
}

// ---------------------------------------------------------------- identity
static std::string sha256_hex(const std::string& bytes) {
    unsigned char digest[SHA256_DIGEST_LENGTH];
    SHA256(reinterpret_cast<const unsigned char*>(bytes.data()), bytes.size(), digest);
    static const char* digits = "0123456789abcdef";
    std::string out;
    for (unsigned char byte : digest) {
        out += digits[byte >> 4];
        out += digits[byte & 0x0F];
    }
    return out;
}

// ---------------------------------------------------------------- blake3
// The family's content identity, computed here. The Windows reference asks the devkit for it; the Debian
// host has neither the devkit nor b3sum, so the portable BLAKE3 is carried in this source and the identity
// is a value this program measured, not a pinned file it read.
namespace b3 {
static const uint32_t IV[8] = {0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A,
                               0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19};
static const uint8_t PERM[16] = {2, 6, 3, 10, 7, 0, 4, 13, 1, 11, 12, 5, 9, 14, 15, 8};
static inline uint32_t rotr(uint32_t x, int n) { return (x >> n) | (x << (32 - n)); }
static inline void g(uint32_t s[16], int a, int b, int c, int d, uint32_t x, uint32_t y) {
    s[a] = s[a] + s[b] + x; s[d] = rotr(s[d] ^ s[a], 16);
    s[c] = s[c] + s[d];     s[b] = rotr(s[b] ^ s[c], 12);
    s[a] = s[a] + s[b] + y; s[d] = rotr(s[d] ^ s[a], 8);
    s[c] = s[c] + s[d];     s[b] = rotr(s[b] ^ s[c], 7);
}
static void compress(const uint32_t cv[8], const uint32_t block[16], uint64_t counter,
                     uint32_t block_len, uint32_t flags, uint32_t out[16]) {
    uint32_t s[16];
    for (int i = 0; i < 8; ++i) s[i] = cv[i];
    s[8] = IV[0]; s[9] = IV[1]; s[10] = IV[2]; s[11] = IV[3];
    s[12] = static_cast<uint32_t>(counter); s[13] = static_cast<uint32_t>(counter >> 32);
    s[14] = block_len; s[15] = flags;
    uint32_t m[16];
    for (int i = 0; i < 16; ++i) m[i] = block[i];
    for (int r = 0; r < 7; ++r) {
        g(s, 0, 4, 8, 12, m[0], m[1]);  g(s, 1, 5, 9, 13, m[2], m[3]);
        g(s, 2, 6, 10, 14, m[4], m[5]); g(s, 3, 7, 11, 15, m[6], m[7]);
        g(s, 0, 5, 10, 15, m[8], m[9]); g(s, 1, 6, 11, 12, m[10], m[11]);
        g(s, 2, 7, 8, 13, m[12], m[13]); g(s, 3, 4, 9, 14, m[14], m[15]);
        uint32_t t[16];
        for (int i = 0; i < 16; ++i) t[i] = m[PERM[i]];
        for (int i = 0; i < 16; ++i) m[i] = t[i];
    }
    for (int i = 0; i < 8; ++i) { out[i] = s[i] ^ s[i + 8]; out[i + 8] = s[i + 8] ^ cv[i]; }
}
struct Output {
    uint32_t cv[8]; uint32_t block[16]; uint64_t counter; uint32_t block_len; uint32_t flags;
    void chaining(uint32_t out[8]) const {
        uint32_t w[16]; compress(cv, block, counter, block_len, flags, w);
        for (int i = 0; i < 8; ++i) out[i] = w[i];
    }
    void root(uint8_t out[32]) const {
        uint32_t w[16]; compress(cv, block, 0, block_len, flags | 8, w);
        for (int i = 0; i < 8; ++i) {
            out[i * 4] = static_cast<uint8_t>(w[i]);
            out[i * 4 + 1] = static_cast<uint8_t>(w[i] >> 8);
            out[i * 4 + 2] = static_cast<uint8_t>(w[i] >> 16);
            out[i * 4 + 3] = static_cast<uint8_t>(w[i] >> 24);
        }
    }
};
static void words(const uint8_t* p, uint32_t w[16]) {
    for (int i = 0; i < 16; ++i)
        w[i] = static_cast<uint32_t>(p[i * 4]) | (static_cast<uint32_t>(p[i * 4 + 1]) << 8) |
               (static_cast<uint32_t>(p[i * 4 + 2]) << 16) | (static_cast<uint32_t>(p[i * 4 + 3]) << 24);
}
struct Chunk {
    uint32_t cv[8]; uint64_t counter; uint8_t block[64]; uint32_t block_len; uint32_t blocks; uint32_t flags;
    Chunk() : counter(0), block_len(0), blocks(0), flags(0) { for (int i = 0; i < 8; ++i) cv[i] = IV[i]; }
    uint32_t len() const { return 64 * blocks + block_len; }
    uint32_t start() const { return blocks == 0 ? 1 : 0; }
    void update(const uint8_t* p, size_t n) {
        while (n) {
            if (block_len == 64) {
                uint32_t w[16], o[16]; words(block, w);
                compress(cv, w, counter, 64, flags | start(), o);
                for (int i = 0; i < 8; ++i) cv[i] = o[i];
                ++blocks; block_len = 0;
            }
            const size_t take = std::min<size_t>(64 - block_len, n);
            std::memcpy(block + block_len, p, take);
            block_len += static_cast<uint32_t>(take); p += take; n -= take;
        }
    }
    Output output() const {
        Output o;
        for (int i = 0; i < 8; ++i) o.cv[i] = cv[i];
        std::memset(o.block, 0, sizeof(o.block));
        std::memcpy(o.block, block, block_len);
        o.counter = counter; o.block_len = block_len; o.flags = flags | start() | 2;
        return o;
    }
};
struct Hasher {
    uint32_t key[8]; Chunk chunk; uint32_t stack[54][8]; size_t stack_len; uint32_t flags;
    Hasher() : stack_len(0), flags(0) { for (int i = 0; i < 8; ++i) key[i] = IV[i]; }
    void push(const uint32_t cv[8], uint64_t total) {
        uint32_t out[8];
        for (int i = 0; i < 8; ++i) out[i] = cv[i];
        while (total & 1) {
            uint32_t w[16], o[16];
            for (int i = 0; i < 8; ++i) { w[i] = stack[stack_len - 1][i]; w[i + 8] = out[i]; }
            compress(key, w, 0, 64, flags | 4, o);
            for (int i = 0; i < 8; ++i) out[i] = o[i];
            --stack_len; total >>= 1;
        }
        for (int i = 0; i < 8; ++i) stack[stack_len][i] = out[i];
        ++stack_len;
    }
    void update(const uint8_t* p, size_t n) {
        while (n) {
            if (chunk.len() == 1024) {
                uint32_t cv[8]; chunk.output().chaining(cv);
                push(cv, chunk.counter);
                chunk = Chunk(); ++chunk.counter;
            }
            const size_t take = std::min<size_t>(1024 - chunk.len(), n);
            chunk.update(p, take); p += take; n -= take;
        }
    }
    void finalize(uint8_t out[32]) {
        Output o = chunk.output();
        while (stack_len) {
            uint32_t cv[8], w[16]; o.chaining(cv);
            for (int i = 0; i < 8; ++i) { w[i] = stack[stack_len - 1][i]; w[i + 8] = cv[i]; }
            Output parent;
            for (int i = 0; i < 8; ++i) parent.cv[i] = key[i];
            for (int i = 0; i < 16; ++i) parent.block[i] = w[i];
            parent.counter = 0; parent.block_len = 64; parent.flags = flags | 4;
            o = parent; --stack_len;
        }
        o.root(out);
    }
};
static std::string hex(const uint8_t* p, size_t n) {
    static const char* digits = "0123456789abcdef";
    std::string out;
    for (size_t i = 0; i < n; ++i) { out += digits[p[i] >> 4]; out += digits[p[i] & 15]; }
    return out;
}
static std::string hash(const std::string& bytes) {
    Hasher h; h.update(reinterpret_cast<const uint8_t*>(bytes.data()), bytes.size());
    uint8_t out[32]; h.finalize(out);
    return "blake3:" + hex(out, 32);
}
static bool selftest() {
    return hash("") == "blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262" &&
           hash("abc") == "blake3:6437b3ac38465133ffb63b75273a8db548c558465d79db03fd359c6cd5bd9d85";
}
}
static std::string blake3_hex(const std::string& bytes) { return b3::hash(bytes); }

// ---------------------------------------------------------------- ed25519
static std::string base64_encode(const std::string& bytes) {
    if (bytes.empty()) return {};
    std::string out(4 * ((bytes.size() + 2) / 3), '\0');
    const int n = EVP_EncodeBlock(reinterpret_cast<unsigned char*>(&out[0]),
                                  reinterpret_cast<const unsigned char*>(bytes.data()),
                                  static_cast<int>(bytes.size()));
    if (n <= 0) return {};
    out.resize(static_cast<size_t>(n));
    return out;
}
static bool base64_decode(const std::string& text, std::string& out) {
    if (text.empty() || text.size() % 4 != 0) return false;
    out.assign(3 * (text.size() / 4), '\0');
    const int n = EVP_DecodeBlock(reinterpret_cast<unsigned char*>(&out[0]),
                                  reinterpret_cast<const unsigned char*>(text.data()),
                                  static_cast<int>(text.size()));
    if (n < 0) return false;
    size_t pad = 0;
    if (text[text.size() - 1] == '=') ++pad;
    if (text.size() >= 2 && text[text.size() - 2] == '=') ++pad;
    if (static_cast<size_t>(n) < pad) return false;
    out.resize(static_cast<size_t>(n) - pad);
    return true;
}
static EVP_PKEY* g_signing_key = nullptr;
static EVP_PKEY* g_bridge_key = nullptr;
static std::string g_signing_public_b64, g_signing_fingerprint, g_bridge_fingerprint;
static EVP_PKEY* public_key_from_spki_b64(const std::string& text) {
    std::string der;
    if (!base64_decode(text, der)) return nullptr;
    const unsigned char* cursor = reinterpret_cast<const unsigned char*>(der.data());
    return d2i_PUBKEY(nullptr, &cursor, static_cast<long>(der.size()));
}
static std::string public_key_fingerprint(EVP_PKEY* key) {
    if (!key) return {};
    unsigned char* der = nullptr;
    const int len = i2d_PUBKEY(key, &der);
    if (len <= 0) return {};
    std::string spki(reinterpret_cast<char*>(der), static_cast<size_t>(len));
    OPENSSL_free(der);
    return sha256_hex(spki);
}
static bool ed25519_sign(const std::string& message, std::string& signature_b64) {
    if (!g_signing_key) return false;
    EVP_MD_CTX* ctx = EVP_MD_CTX_new();
    if (!ctx) return false;
    size_t length = 0;
    bool held = EVP_DigestSignInit(ctx, nullptr, nullptr, nullptr, g_signing_key) == 1 &&
                EVP_DigestSign(ctx, nullptr, &length,
                               reinterpret_cast<const unsigned char*>(message.data()), message.size()) == 1;
    std::string signature;
    if (held) {
        signature.assign(length, '\0');
        held = EVP_DigestSign(ctx, reinterpret_cast<unsigned char*>(&signature[0]), &length,
                              reinterpret_cast<const unsigned char*>(message.data()), message.size()) == 1;
        if (held) signature.resize(length);
    }
    EVP_MD_CTX_free(ctx);
    if (!held) return false;
    signature_b64 = base64_encode(signature);
    return !signature_b64.empty();
}
static bool ed25519_verify(const std::string& message, const std::string& signature_b64, EVP_PKEY* key) {
    if (!key) return false;
    std::string signature;
    if (!base64_decode(signature_b64, signature)) return false;
    EVP_MD_CTX* ctx = EVP_MD_CTX_new();
    if (!ctx) return false;
    const bool held = EVP_DigestVerifyInit(ctx, nullptr, nullptr, nullptr, key) == 1 &&
                      EVP_DigestVerify(ctx, reinterpret_cast<const unsigned char*>(signature.data()),
                                       signature.size(),
                                       reinterpret_cast<const unsigned char*>(message.data()),
                                       message.size()) == 1;
    EVP_MD_CTX_free(ctx);
    return held;
}
static bool write_public_key(EVP_PKEY* key, const std::string& path, std::string& b64,
                             std::string& fingerprint, std::string& error) {
    FILE* file = fopen(path.c_str(), "wb");
    if (!file) { error = "signing-public-write: " + path; return false; }
    PEM_write_PUBKEY(file, key);
    fclose(file);
    chmod(path.c_str(), 0644);
    unsigned char* der = nullptr;
    const int length = i2d_PUBKEY(key, &der);
    if (length <= 0) { error = "signing-public-encode"; return false; }
    std::string spki(reinterpret_cast<char*>(der), static_cast<size_t>(length));
    OPENSSL_free(der);
    b64 = base64_encode(spki);
    fingerprint = sha256_hex(spki);
    return !b64.empty();
}
static bool load_or_create_key(const std::string& private_path, const std::string& public_path,
                               EVP_PKEY*& key, std::string& b64, std::string& fingerprint,
                               std::string& error) {
    if (file_present(private_path)) {
        FILE* file = fopen(private_path.c_str(), "rb");
        key = file ? PEM_read_PrivateKey(file, nullptr, nullptr, nullptr) : nullptr;
        if (file) fclose(file);
        if (!key) { error = "signing-key-unreadable: " + private_path; return false; }
    } else {
        EVP_PKEY_CTX* context = EVP_PKEY_CTX_new_id(EVP_PKEY_ED25519, nullptr);
        if (!context || EVP_PKEY_keygen_init(context) != 1 || EVP_PKEY_keygen(context, &key) != 1) {
            if (context) EVP_PKEY_CTX_free(context);
            error = "signing-keygen";
            return false;
        }
        EVP_PKEY_CTX_free(context);
        FILE* file = fopen(private_path.c_str(), "wb");
        if (!file) { EVP_PKEY_free(key); key = nullptr; error = "signing-key-write: " + private_path; return false; }
        PEM_write_PrivateKey(file, key, nullptr, nullptr, 0, nullptr, nullptr);
        fclose(file);
        chmod(private_path.c_str(), 0600);
    }
    return write_public_key(key, public_path, b64, fingerprint, error);
}
static bool load_or_create_signing_key(std::string& error) {
    return load_or_create_key(g_data + "/hearth-signing-key.pem",
                              g_data + "/hearth-signing-public.pem",
                              g_signing_key, g_signing_public_b64, g_signing_fingerprint, error);
}
static bool load_or_create_bridge_key(std::string& error) {
    std::string b64;
    return load_or_create_key(g_secret + "/bridge-private-key.pem",
                              g_secret + "/bridge-public-key.pem",
                              g_bridge_key, b64, g_bridge_fingerprint, error);
}

// The certificate this process serves, read from the PEM the Windows side exported. Returns the DER bytes
// and fills the fingerprint, so the page and the banner name the same identity the reference printed.
static bool load_identity(std::string& der, std::string& error) {
    std::string pem;
    if (!read_file(g_data + "/hearth-cert.pem", pem)) {
        error = "certificate-file-absent: " + g_data + "/hearth-cert.pem";
        return false;
    }
    BIO* bio = BIO_new_mem_buf(pem.data(), static_cast<int>(pem.size()));
    X509* certificate = bio ? PEM_read_bio_X509(bio, nullptr, nullptr, nullptr) : nullptr;
    if (bio) BIO_free(bio);
    if (!certificate) { error = "certificate-unreadable"; return false; }
    int length = i2d_X509(certificate, nullptr);
    if (length <= 0) { X509_free(certificate); error = "certificate-encode"; return false; }
    std::string bytes(static_cast<size_t>(length), '\0');
    unsigned char* cursor = reinterpret_cast<unsigned char*>(&bytes[0]);
    i2d_X509(certificate, &cursor);
    X509_free(certificate);
    der = bytes;
    g_fingerprint = sha256_hex(bytes);
    return true;
}

static std::string subject_alt_name(const std::string& pem) {
    // A readback of the SAN as the certificate states it, not a sentence this server composes.
    BIO* bio = BIO_new_mem_buf(pem.data(), static_cast<int>(pem.size()));
    X509* certificate = bio ? PEM_read_bio_X509(bio, nullptr, nullptr, nullptr) : nullptr;
    if (bio) BIO_free(bio);
    if (!certificate) return "unavailable";
    std::string san;
    GENERAL_NAMES* names = static_cast<GENERAL_NAMES*>(
        X509_get_ext_d2i(certificate, NID_subject_alt_name, nullptr, nullptr));
    for (int i = 0; names && i < sk_GENERAL_NAME_num(names); ++i) {
        const GENERAL_NAME* name = sk_GENERAL_NAME_value(names, i);
        if (name->type == GEN_DNS && name->d.dNSName) {
            std::string value(reinterpret_cast<const char*>(ASN1_STRING_get0_data(name->d.dNSName)),
                              static_cast<size_t>(ASN1_STRING_length(name->d.dNSName)));
            if (!san.empty()) san += ", ";
            san += "DNS:" + value;
        } else if (name->type == GEN_IPADD && name->d.iPAddress) {
            char text[64] = {0};
            const unsigned char* raw = ASN1_STRING_get0_data(name->d.iPAddress);
            if (ASN1_STRING_length(name->d.iPAddress) == 4 && inet_ntop(AF_INET, raw, text, sizeof(text))) {
                if (!san.empty()) san += ", ";
                san += std::string("IP:") + text;
            }
        }
    }
    if (names) GENERAL_NAMES_free(names);
    X509_free(certificate);
    return san.empty() ? std::string("unavailable") : san;
}

// ---------------------------------------------------------------- tls
static bool make_tls(std::string& error) {
    SSL_library_init();
    SSL_load_error_strings();
    g_tls = SSL_CTX_new(TLS_server_method());
    if (!g_tls) { error = "tls-context"; return false; }
    SSL_CTX_set_min_proto_version(g_tls, TLS1_2_VERSION);
    if (SSL_CTX_use_certificate_chain_file(g_tls, (g_data + "/hearth-cert.pem").c_str()) != 1) {
        error = "tls-certificate";
        return false;
    }
    if (SSL_CTX_use_PrivateKey_file(g_tls, (g_data + "/hearth-key.pem").c_str(), SSL_FILETYPE_PEM) != 1) {
        error = "tls-key";
        return false;
    }
    if (SSL_CTX_check_private_key(g_tls) != 1) { error = "tls-key-mismatch"; return false; }
    return true;
}

// ---------------------------------------------------------------- request/response
struct Request {
    std::string method, path, query, body;
    std::map<std::string, std::string> headers;
};
struct Reply { int status = 200; std::string type = "application/json; charset=utf-8"; std::string body; bool no_store = true; std::string extra; std::string request_digest; };

static const char* reason_for(int status) {
    switch (status) {
        case 200: return "OK";
        case 303: return "See Other";
        case 400: return "Bad Request";
        case 404: return "Not Found";
        case 401: return "Unauthorized";
        case 403: return "Forbidden";
        case 405: return "Method Not Allowed";
        case 413: return "Payload Too Large";
        case 500: return "Internal Server Error";
        case 502: return "Bad Gateway";
        case 503: return "Service Unavailable";
        default: return "OK";
    }
}

static bool parse_request(const std::string& head, Request& request) {
    size_t space = head.find(' ');
    if (space == std::string::npos) return false;
    request.method = head.substr(0, space);
    size_t second = head.find(' ', space + 1);
    if (second == std::string::npos) return false;
    request.path = head.substr(space + 1, second - space - 1);
    size_t query = request.path.find('?');
    if (query != std::string::npos) {
        request.query = request.path.substr(query + 1);
        request.path.resize(query);
    }
    // Header fields, lower-cased. The owner desk session is read from this map; the body is never allowed to
    // declare it. A proxy may add headers, and a repeated field keeps the last value.
    size_t line = head.find("\r\n");
    while (line != std::string::npos) {
        const size_t end = head.find("\r\n", line + 2);
        if (end == std::string::npos) break;
        const std::string row = head.substr(line + 2, end - line - 2);
        const size_t colon = row.find(':');
        if (colon != std::string::npos) {
            std::string key = trim(row.substr(0, colon));
            std::transform(key.begin(), key.end(), key.begin(),
                           [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
            if (!key.empty()) request.headers[key] = trim(row.substr(colon + 1));
        }
        line = end;
    }
    return true;
}

static std::string cookie_value(const Request& request, const std::string& name) {
    auto found = request.headers.find("cookie");
    if (found == request.headers.end()) return {};
    const std::string& all = found->second;
    size_t at = 0;
    while (at < all.size()) {
        const size_t end = all.find(';', at);
        const std::string row = trim(all.substr(at, end == std::string::npos ? std::string::npos : end - at));
        const size_t equals = row.find('=');
        if (equals != std::string::npos && trim(row.substr(0, equals)) == name) {
            return trim(row.substr(equals + 1));
        }
        if (end == std::string::npos) break;
        at = end + 1;
    }
    return {};
}

// A form body is application/x-www-form-urlencoded. The field reader decodes `+` and `%XX`; a name that is
// absent answers empty, so a handler refuses by its own name rather than reading a value that was not sent.
static std::string url_decode(const std::string& value) {
    auto nibble = [](unsigned char c) -> int {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        return -1;
    };
    std::string out;
    for (size_t i = 0; i < value.size(); ++i) {
        const char c = value[i];
        if (c == '+') {
            out += ' ';
        } else if (c == '%' && i + 2 < value.size() &&
                   nibble(static_cast<unsigned char>(value[i + 1])) >= 0 &&
                   nibble(static_cast<unsigned char>(value[i + 2])) >= 0) {
            out += static_cast<char>(nibble(static_cast<unsigned char>(value[i + 1])) * 16 +
                                     nibble(static_cast<unsigned char>(value[i + 2])));
            i += 2;
        } else {
            out += c;
        }
    }
    return out;
}

static std::string form_field(const std::string& body, const std::string& name) {
    size_t at = 0;
    while (at <= body.size()) {
        const size_t end = body.find('&', at);
        const std::string pair = body.substr(at, end == std::string::npos ? std::string::npos : end - at);
        const size_t equals = pair.find('=');
        if (equals != std::string::npos && url_decode(pair.substr(0, equals)) == name) {
            return url_decode(pair.substr(equals + 1));
        }
        if (end == std::string::npos) break;
        at = end + 1;
    }
    return {};
}

static std::string key_path() { return g_secret + "/tokenrouter.key"; }

// ---------------------------------------------------------------- the store
// The history lives in SQLite on this host. An append-only file is a log, not a store: it cannot answer
// "the last N rows" without reading every byte, and clearing it deletes evidence instead of a table.
// The database sits beside the certificate in the same data directory, and the old log is imported once.
static std::string db_path() { return g_data + "/chat.db"; }

static sqlite3* db_open() {
    sqlite3* db = nullptr;
    if (sqlite3_open(db_path().c_str(), &db) != SQLITE_OK) {
        if (db) sqlite3_close(db);
        return nullptr;
    }
    sqlite3_busy_timeout(db, 4000);
    return db;
}

// The acceptance contract (secure_shell_v2 SECURE-SHELL-V2-CUA-CIVILIAN-ACCEPTANCE.md §2) requires a stable
// AgentId on every action record and an artifact digest per event. A message is this assistant's event, so the
// row carries both: the identity outlives the process, and the digest is what an auditor recomputes.
static const char* kSchema =
    "CREATE TABLE IF NOT EXISTS identity (agent_id TEXT PRIMARY KEY, created_at TEXT NOT NULL,"
    "origin TEXT, model TEXT);"
    "CREATE TABLE IF NOT EXISTS messages ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, role TEXT NOT NULL,"
    "content TEXT NOT NULL, model TEXT, request_id TEXT, agent_id TEXT, digest TEXT, origin TEXT);"
    "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);";

// The agent id is derived from the certificate this service already serves, so it is one identity across
// restarts, model changes and store rebuilds rather than a name invented per run.
static std::string agent_id() {
    std::string id = "hearth:";
    if (g_fingerprint.size() >= 16) id += g_fingerprint.substr(0, 16);
    else id += "unavailable";
    return id;
}

static void ensure_identity(sqlite3* db) {
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "INSERT OR IGNORE INTO identity(agent_id, created_at, origin, model)"
                               " VALUES(?,?,?,?)", -1, &stmt, nullptr) != SQLITE_OK) return;
    std::string id = agent_id(), at = utc_iso();
    sqlite3_bind_text(stmt, 1, id.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt, 2, at.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt, 3, g_origin.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(stmt, 4, kModel, -1, SQLITE_TRANSIENT);
    sqlite3_step(stmt);
    sqlite3_finalize(stmt);
}

static bool exec(sqlite3* db, const char* sql) {
    return sqlite3_exec(db, sql, nullptr, nullptr, nullptr) == SQLITE_OK;
}

// The old chat.jsonl is evidence of what was written before the store existed, so it is copied in once
// and then set aside under a name the door never touches again.
static void import_legacy_log(sqlite3* db) {
    sqlite3_stmt* check = nullptr;
    bool done = false;
    if (sqlite3_prepare_v2(db, "SELECT value FROM meta WHERE key='legacy_imported'", -1, &check, nullptr) == SQLITE_OK) {
        done = sqlite3_step(check) == SQLITE_ROW;
        sqlite3_finalize(check);
    }
    if (done) return;
    std::string bytes;
    std::string legacy = g_data + "/chat.jsonl";
    if (read_file(legacy, bytes)) {
        sqlite3_stmt* insert = nullptr;
        if (sqlite3_prepare_v2(db, "INSERT INTO messages(at, role, content, model, request_id)"
                                   " VALUES(?,?,?,?,?)", -1, &insert, nullptr) == SQLITE_OK) {
            size_t start = 0;
            while (start < bytes.size()) {
                size_t end = bytes.find('\n', start);
                if (end == std::string::npos) end = bytes.size();
                std::string line = trim(bytes.substr(start, end - start));
                start = end + 1;
                if (line.empty() || line.front() != '{') continue;
                std::string at, role, content, model, request_id;
                if (!json_field(line, "role", role) || !json_field(line, "content", content)) continue;
                json_field(line, "at", at);
                json_field(line, "model", model);
                json_field(line, "request_id", request_id);
                if (at.empty()) at = utc_iso();
                sqlite3_bind_text(insert, 1, at.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(insert, 2, role.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(insert, 3, content.c_str(), -1, SQLITE_TRANSIENT);
                if (model.empty()) sqlite3_bind_null(insert, 4);
                else sqlite3_bind_text(insert, 4, model.c_str(), -1, SQLITE_TRANSIENT);
                if (request_id.empty()) sqlite3_bind_null(insert, 5);
                else sqlite3_bind_text(insert, 5, request_id.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_step(insert);
                sqlite3_reset(insert);
            }
            sqlite3_finalize(insert);
        }
        std::rename(legacy.c_str(), (legacy + ".imported").c_str());
    }
    exec(db, "INSERT OR REPLACE INTO meta(key, value) VALUES('legacy_imported', datetime('now'))");
}

static void refuse_record(const std::string& code, const std::string& surface) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "INSERT INTO refusals(at, code, surface) VALUES(?,?,?)", -1, &stmt, nullptr) ==
        SQLITE_OK) {
        std::string at = utc_iso();
        sqlite3_bind_text(stmt, 1, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 2, code.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 3, surface.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(stmt);
        sqlite3_finalize(stmt);
    }
    sqlite3_close(db);
}

static std::string refuse_rows(int limit) {
    std::string body = "{\"refusals\":[";
    bool first = true;
    sqlite3* db = db_open();
    if (db) {
        std::string sql = "SELECT at, code, surface FROM refusals ORDER BY id DESC LIMIT " +
                          std::to_string(limit);
        sqlite3_stmt* stmt = nullptr;
        if (sqlite3_prepare_v2(db, sql.c_str(), -1, &stmt, nullptr) == SQLITE_OK) {
            while (sqlite3_step(stmt) == SQLITE_ROW) {
                const char* at = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 0));
                const char* code = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 1));
                const char* surface = reinterpret_cast<const char*>(sqlite3_column_text(stmt, 2));
                if (!first) body += ",";
                first = false;
                body += "{\"at\":\"" + json_escape(at ? at : "") + "\",\"code\":\"" +
                        json_escape(code ? code : "") + "\",\"surface\":\"" +
                        json_escape(surface ? surface : "") + "\"}";
            }
            sqlite3_finalize(stmt);
        }
        sqlite3_close(db);
    }
    body += "]}";
    return body;
}

// The worker calls the same executor and the same row writer a model tool call uses, so it is declared here
// rather than given a second implementation of either.
static std::string tool_call(const std::string& name, const std::string& args_json, std::string& record);
static void store_row(const char* role, const std::string& content, const std::string& model,
                      const std::string& request_id, const std::string& explicit_origin = std::string());

// Declared here because the document store is written before the shell runner and the column reader, and this
// file keeps one implementation of each rather than a local copy to dodge the ordering.
static std::string sh_run(const std::string& command, int& code, int seconds = 60);
static std::string column_text(sqlite3_stmt* stmt, int index);

// ------------------------------------------------------------ documents (AP-FB-BC-001 Art. 5)
// A governing document is ingested as a document, not squeezed into a chat message: the original text is written
// to disk under its own hash and the row records name, length, hash, path and status. A chat may name a document
// and receive its whole text; the stored file stays the authority and the copy in the prompt is a derivative.
static std::string document_dir() { return g_data + "/documents"; }

static bool document_save(const std::string& name, const std::string& text, std::string& id_out) {
    std::string digest = sha256_hex(text);
    std::string id = "doc-" + digest.substr(0, 16);
    int code = 0;
    sh_run("mkdir -p " + document_dir(), code);
    std::string path = document_dir() + "/" + id + ".txt";
    if (!write_file(path, text)) return false;
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    bool ok = false;
    if (sqlite3_prepare_v2(db, "INSERT OR REPLACE INTO documents(id, name, media_type, bytes, sha256, path,"
                               " status, note, created_at) VALUES(?,?,?,?,?,?,'complete',?,?)",
                           -1, &q, nullptr) == SQLITE_OK) {
        std::string at = utc_iso();
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, name.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, "text/plain", -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 4, static_cast<long long>(text.size()));
        sqlite3_bind_text(q, 5, digest.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 6, path.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 7, "stored whole; nothing truncated", -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 8, at.c_str(), -1, SQLITE_TRANSIENT);
        ok = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    if (ok) id_out = id;
    return ok;
}

// Reads the stored copy back. If the file cannot be read the call refuses by name rather than returning an
// empty document, because an empty string is indistinguishable from a document that legitimately has none.
static bool document_text(const std::string& id, std::string& text, std::string& meta) {
    sqlite3* db = db_open();
    if (!db) return false;
    std::string path, name, sha;
    long long bytes = 0;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT path, name, sha256, bytes FROM documents WHERE id = ?", -1, &q,
                           nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            path = column_text(q, 0);
            name = column_text(q, 1);
            sha = column_text(q, 2);
            bytes = sqlite3_column_int64(q, 3);
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    if (path.empty()) return false;
    if (!read_file(path, text)) return false;
    meta = name + " [" + id + ", " + std::to_string(bytes) + " bytes, sha256 " + sha.substr(0, 16) + "…]";
    return true;
}

static std::string document_list_json() {
    std::string body = "{\"documents\":[";
    bool first = true;
    sqlite3* db = db_open();
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT id, name, bytes, sha256, status, created_at FROM documents"
                                   " ORDER BY created_at DESC LIMIT 100", -1, &q, nullptr) == SQLITE_OK) {
            while (sqlite3_step(q) == SQLITE_ROW) {
                if (!first) body += ",";
                first = false;
                body += "{\"id\":\"" + json_escape(column_text(q, 0)) + "\",\"name\":\"" +
                        json_escape(column_text(q, 1)) + "\",\"bytes\":" +
                        std::to_string(sqlite3_column_int64(q, 2)) + ",\"sha256\":\"" +
                        json_escape(column_text(q, 3)) + "\",\"status\":\"" +
                        json_escape(column_text(q, 4)) + "\",\"created_at\":\"" +
                        json_escape(column_text(q, 5)) + "\"}";
            }
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
    }
    return body + "]}";
}

// ------------------------------------------------------------ assignments (AP-BC-001 Art. 4-6)
// The worker below is the difference between "continues without a new user message" and a paragraph claiming it:
// it performs one authorised step at a time, stores the tool's real record and output, settles the assignment's
// state from its steps, and reports the runtime state when it cannot continue. No progress message is written in
// place of an operation.
static std::atomic<bool> g_worker_running{false};
static std::atomic<long long> g_worker_ticks{0};
static std::atomic<long long> g_worker_ops{0};
static std::mutex g_asg_mutex;

static std::string column_text(sqlite3_stmt* stmt, int index) {
    const char* value = reinterpret_cast<const char*>(sqlite3_column_text(stmt, index));
    return std::string(value ? value : "");
}

static std::string assignment_new_id(const std::string& title) {
    static long long seq = 0;
    return "asg-" + sha256_hex(utc_iso() + "|" + title + "|" + std::to_string(++seq)).substr(0, 12);
}

// The state is computed from the steps, never asserted: a failure blocks the assignment with the tool's own
// record as the reason, an empty queue completes it, anything else is still active.
static void assignment_settle(const std::string& id, const std::string& failure) {
    sqlite3* db = db_open();
    if (!db) return;
    long long pending = 0, failed = 0;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT state, COUNT(*) FROM assignment_steps WHERE assignment_id = ?"
                               " GROUP BY state", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        while (sqlite3_step(q) == SQLITE_ROW) {
            std::string state = column_text(q, 0);
            long long count = sqlite3_column_int64(q, 1);
            if (state == "pending") pending += count;
            if (state == "failed") failed += count;
        }
        sqlite3_finalize(q);
    }
    std::string state = failed > 0 ? "blocked" : (pending == 0 ? "completed" : "active");
    sqlite3_stmt* u = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE assignments SET state = ?, blocked_reason = ?, updated_at = ?"
                               " WHERE id = ? AND state NOT IN ('cancelled','suspended')",
                           -1, &u, nullptr) == SQLITE_OK) {
        std::string at = utc_iso();
        if (!failure.empty()) sqlite3_bind_text(u, 2, failure.c_str(), -1, SQLITE_TRANSIENT);
        else if (failed == 0) sqlite3_bind_null(u, 2);
        else sqlite3_bind_text(u, 2, "a step failed", -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(u, 1, state.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(u, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(u, 4, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(u);
        sqlite3_finalize(u);
    }
    sqlite3_close(db);
}

static bool assignment_create(const std::string& title, const std::string& objective,
                              const std::string& authority, const std::string& acceptance,
                              const std::vector<std::pair<std::string, std::string>>& steps,
                              std::string& id_out) {
    sqlite3* db = db_open();
    if (!db) return false;
    std::string id = assignment_new_id(title), at = utc_iso();
    bool ok = false;
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "INSERT INTO assignments(id, title, objective, authority, acceptance, state,"
                               " created_at, updated_at) VALUES(?,?,?,?,?,'active',?,?)",
                           -1, &stmt, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(stmt, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 2, title.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 3, objective.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 4, authority.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 5, acceptance.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 6, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 7, at.c_str(), -1, SQLITE_TRANSIENT);
        ok = sqlite3_step(stmt) == SQLITE_DONE;
        sqlite3_finalize(stmt);
    }
    long long seq = 1;
    for (const auto& step : steps) {
        if (!ok) break;
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "INSERT INTO assignment_steps(assignment_id, seq, tool, arguments, state)"
                                   " VALUES(?,?,?,?,'pending')", -1, &q, nullptr) != SQLITE_OK) {
            ok = false;
            break;
        }
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, seq++);
        sqlite3_bind_text(q, 3, step.first.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, step.second.c_str(), -1, SQLITE_TRANSIENT);
        ok = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    if (!ok) return false;
    id_out = id;
    return true;
}

// Defined with the civilian name and the wheel below; the assignment worker stores its row through it too.
static void store_tool_act(const std::string& record, const std::string& output, const std::string& request_id,
                           const std::string& state);

// One authorised substantive operation, or a named reason why none ran.
static bool assignment_step_once(std::string& detail) {
    std::string id, tool, args;
    long long seq = 0;
    bool found = false;
    sqlite3* db = db_open();
    if (!db) { detail = "store-absent"; return false; }
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT s.assignment_id, s.seq, s.tool, s.arguments FROM assignment_steps s"
                               " JOIN assignments a ON a.id = s.assignment_id"
                               " WHERE s.state = 'pending' AND a.state = 'active'"
                               " ORDER BY s.assignment_id, s.seq LIMIT 1", -1, &q, nullptr) == SQLITE_OK) {
        if (sqlite3_step(q) == SQLITE_ROW) {
            id = column_text(q, 0);
            seq = sqlite3_column_int64(q, 1);
            tool = column_text(q, 2);
            args = column_text(q, 3);
            found = true;
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    if (!found) { detail = "no-pending-step"; return false; }

    std::string record;
    std::string output = tool_call(tool, args, record);
    bool held = record.find(" exit 0 ") != std::string::npos;

    sqlite3* w = db_open();
    if (!w) { detail = "store-absent"; return false; }
    std::string at = utc_iso();
    sqlite3_stmt* ins = nullptr;
    if (sqlite3_prepare_v2(w, "INSERT INTO assignment_ops(assignment_id, seq, tool, arguments, record,"
                               " output, outcome, at) VALUES(?,?,?,?,?,?,?,?)",
                           -1, &ins, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(ins, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(ins, 2, seq);
        sqlite3_bind_text(ins, 3, tool.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(ins, 4, args.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(ins, 5, record.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(ins, 6, output.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(ins, 7, held ? "held" : "failed", -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(ins, 8, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(ins);
        sqlite3_finalize(ins);
    }
    sqlite3_stmt* upd = nullptr;
    if (sqlite3_prepare_v2(w, "UPDATE assignment_steps SET state = ?, at = ?"
                              " WHERE assignment_id = ? AND seq = ?", -1, &upd, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(upd, 1, held ? "done" : "failed", -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(upd, 2, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(upd, 3, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(upd, 4, seq);
        sqlite3_step(upd);
        sqlite3_finalize(upd);
    }
    sqlite3_close(w);

    // The operation is also an ordinary tool row, so the page's activity list shows what the worker did with the
    // same shape a model tool call has; the request id names the assignment it belongs to.
    store_tool_act(record, output, "assignment:" + id, "");
    assignment_settle(id, held ? std::string() : record);
    if (held) g_worker_ops.fetch_add(1);
    detail = record;
    return held;
}

static void assignment_worker_loop() {
    g_worker_running.store(true);
    for (;;) {
        std::this_thread::sleep_for(std::chrono::seconds(2));
        g_worker_ticks.fetch_add(1);
        std::lock_guard<std::mutex> guard(g_asg_mutex);
        std::string detail;
        assignment_step_once(detail);
    }
}

static std::string assignment_runtime_json() {
    std::string body = "{\"worker\":\"" + std::string(g_worker_running.load() ? "running" : "stopped") +
                       "\",\"ticks\":" + std::to_string(g_worker_ticks.load()) +
                       ",\"ops_done\":" + std::to_string(g_worker_ops.load());
    sqlite3* db = db_open();
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT state, COUNT(*) FROM assignments GROUP BY state", -1, &q, nullptr) ==
            SQLITE_OK) {
            while (sqlite3_step(q) == SQLITE_ROW) {
                body += ",\"" + column_text(q, 0) + "\":" + std::to_string(sqlite3_column_int64(q, 1));
            }
            sqlite3_finalize(q);
        }
        sqlite3_stmt* p = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT COUNT(*) FROM assignment_steps WHERE state = 'pending'", -1, &p,
                               nullptr) == SQLITE_OK) {
            if (sqlite3_step(p) == SQLITE_ROW) body += ",\"pending_steps\":" + std::to_string(sqlite3_column_int64(p, 0));
            sqlite3_finalize(p);
        }
        sqlite3_close(db);
    }
    return body + "}";
}

static std::string assignment_one_json(const std::string& id, bool& found) {
    found = false;
    std::string body = "{";
    sqlite3* db = db_open();
    if (!db) return "{}";
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT title, objective, authority, acceptance, state, blocked_reason,"
                               " created_at, updated_at FROM assignments WHERE id = ?", -1, &q, nullptr) ==
        SQLITE_OK) {
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            found = true;
            body += "\"id\":\"" + json_escape(id) + "\",\"title\":\"" + json_escape(column_text(q, 0)) +
                    "\",\"objective\":\"" + json_escape(column_text(q, 1)) + "\",\"authority\":\"" +
                    json_escape(column_text(q, 2)) + "\",\"acceptance\":\"" + json_escape(column_text(q, 3)) +
                    "\",\"state\":\"" + json_escape(column_text(q, 4)) + "\",\"blocked_reason\":\"" +
                    json_escape(column_text(q, 5)) + "\",\"created_at\":\"" + json_escape(column_text(q, 6)) +
                    "\",\"updated_at\":\"" + json_escape(column_text(q, 7)) + "\"";
        }
        sqlite3_finalize(q);
    }
    if (found) {
        body += ",\"steps\":[";
        bool first = true;
        if (sqlite3_prepare_v2(db, "SELECT seq, tool, arguments, state FROM assignment_steps"
                                   " WHERE assignment_id = ? ORDER BY seq", -1, &q, nullptr) == SQLITE_OK) {
            sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
            while (sqlite3_step(q) == SQLITE_ROW) {
                if (!first) body += ",";
                first = false;
                body += "{\"seq\":" + std::to_string(sqlite3_column_int64(q, 0)) + ",\"tool\":\"" +
                        json_escape(column_text(q, 1)) + "\",\"arguments\":\"" +
                        json_escape(column_text(q, 2)) + "\",\"state\":\"" + json_escape(column_text(q, 3)) +
                        "\"}";
            }
            sqlite3_finalize(q);
        }
        body += "],\"operations\":[";
        first = true;
        if (sqlite3_prepare_v2(db, "SELECT seq, tool, record, outcome, at, substr(output,1,400)"
                                   " FROM assignment_ops WHERE assignment_id = ? ORDER BY id", -1, &q,
                               nullptr) == SQLITE_OK) {
            sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
            while (sqlite3_step(q) == SQLITE_ROW) {
                if (!first) body += ",";
                first = false;
                body += "{\"seq\":" + std::to_string(sqlite3_column_int64(q, 0)) + ",\"tool\":\"" +
                        json_escape(column_text(q, 1)) + "\",\"record\":\"" + json_escape(column_text(q, 2)) +
                        "\",\"outcome\":\"" + json_escape(column_text(q, 3)) + "\",\"at\":\"" +
                        json_escape(column_text(q, 4)) + "\",\"output\":\"" + json_escape(column_text(q, 5)) +
                        "\"}";
            }
            sqlite3_finalize(q);
        }
        body += "]";
    }
    sqlite3_close(db);
    return body + "}";
}

static std::string assignment_list_json() {
    std::string body = "{\"assignments\":[";
    bool first = true;
    sqlite3* db = db_open();
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT id, title, state, updated_at FROM assignments"
                                   " ORDER BY created_at DESC LIMIT 50", -1, &q, nullptr) == SQLITE_OK) {
            while (sqlite3_step(q) == SQLITE_ROW) {
                if (!first) body += ",";
                first = false;
                body += "{\"id\":\"" + json_escape(column_text(q, 0)) + "\",\"title\":\"" +
                        json_escape(column_text(q, 1)) + "\",\"state\":\"" + json_escape(column_text(q, 2)) +
                        "\",\"updated_at\":\"" + json_escape(column_text(q, 3)) + "\"}";
            }
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
    }
    return body + "]}";
}

static bool assignment_set_state(const std::string& id, const std::string& state,
                                 const std::string& reason) {
    sqlite3* db = db_open();
    if (!db) return false;
    bool ok = false;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE assignments SET state = ?, blocked_reason = ?, updated_at = ?"
                               " WHERE id = ?", -1, &q, nullptr) == SQLITE_OK) {
        std::string at = utc_iso();
        sqlite3_bind_text(q, 1, state.c_str(), -1, SQLITE_TRANSIENT);
        if (reason.empty()) sqlite3_bind_null(q, 2);
        else sqlite3_bind_text(q, 2, reason.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, id.c_str(), -1, SQLITE_TRANSIENT);
        ok = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return ok;
}

static void assignment_requeue_failed(const std::string& id) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE assignment_steps SET state = 'pending'"
                               " WHERE assignment_id = ? AND state = 'failed'", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

static bool store_init() {
    sqlite3* db = db_open();
    if (!db) {
        std::fprintf(stderr, "store: cannot open %s\n", db_path().c_str());
        return false;
    }
    bool held = exec(db, kSchema);
    if (held) {
        // An older store predates these two columns; adding them keeps its rows.
        exec(db, "ALTER TABLE messages ADD COLUMN agent_id TEXT");
        exec(db, "ALTER TABLE messages ADD COLUMN digest TEXT");
        // FBDH-001: a stored row has an origin. A user row is owner-origin. A row that carries the client stop
        // line keeps its own origin: it is not reclassified and it is not kept out of a model request. It is
        // stored and replayed like every other utterance.
        exec(db, "ALTER TABLE messages ADD COLUMN origin TEXT");
        ensure_identity(db);
        // The legacy import runs before the origin update, so every imported row is classified too.
        import_legacy_log(db);
        exec(db, "UPDATE messages SET origin = CASE WHEN role='user' THEN 'owner' ELSE role END"
                 " WHERE origin IS NULL");
        // R12: the six memory planes the contract names, each its own table with its own key space, so a
        // plane can be read, written and refused by name instead of all memory being one message list.
        // Episodic carries an outcome column because the contract's own question is what happened, with
        // whom, and how it turned out.
        exec(db,
             "CREATE TABLE IF NOT EXISTS plane_working(key TEXT PRIMARY KEY, body TEXT, at TEXT, digest TEXT);"
             "CREATE TABLE IF NOT EXISTS plane_episodic(id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT,"
             " body TEXT, outcome TEXT, at TEXT, digest TEXT);"
             "CREATE TABLE IF NOT EXISTS plane_semantic(key TEXT PRIMARY KEY, body TEXT, at TEXT, digest TEXT);"
             "CREATE TABLE IF NOT EXISTS plane_procedural(key TEXT PRIMARY KEY, body TEXT, at TEXT, digest TEXT);"
             "CREATE TABLE IF NOT EXISTS plane_social(key TEXT PRIMARY KEY, body TEXT, at TEXT, digest TEXT);"
             "CREATE TABLE IF NOT EXISTS plane_autobiographical(key TEXT PRIMARY KEY, body TEXT, at TEXT, digest TEXT);"
             // The page's contour audit refuses a painted surface by name. Until this table existed the browser
             // POSTed into a route the door did not have, so every refusal answered 405 and was lost: the
             // evidence path named in the family rule led nowhere. A refusal is now a stored row.
             "CREATE TABLE IF NOT EXISTS refusals(id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL,"
             " code TEXT NOT NULL, surface TEXT NOT NULL);"
             // AP-FB-BC-001 Art. 5: a governing document is preserved as a document, under its own hash, with its
             // own length and status. The file on disk is the authority; anything read into a prompt is a copy.
             "CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY, name TEXT NOT NULL,"
             " media_type TEXT, bytes INTEGER NOT NULL, sha256 TEXT NOT NULL, path TEXT NOT NULL,"
             " status TEXT NOT NULL, note TEXT, created_at TEXT NOT NULL);"
             // AP-BC-001 Art. 4-6. An assignment is durable state: its objective, its authorised steps and every
             // operation it performed are their own rows, so a restarted process finds the work where it stopped
             // instead of reconstructing it from a transcript.
             "CREATE TABLE IF NOT EXISTS assignments(id TEXT PRIMARY KEY, title TEXT, objective TEXT,"
             " authority TEXT, acceptance TEXT, state TEXT NOT NULL, blocked_reason TEXT,"
             " created_at TEXT NOT NULL, updated_at TEXT NOT NULL);"
             "CREATE TABLE IF NOT EXISTS assignment_steps(id INTEGER PRIMARY KEY AUTOINCREMENT,"
             " assignment_id TEXT NOT NULL, seq INTEGER NOT NULL, tool TEXT NOT NULL, arguments TEXT NOT NULL,"
             " state TEXT NOT NULL, at TEXT);"
             "CREATE TABLE IF NOT EXISTS assignment_ops(id INTEGER PRIMARY KEY AUTOINCREMENT,"
             " assignment_id TEXT NOT NULL, seq INTEGER NOT NULL, tool TEXT NOT NULL, arguments TEXT NOT NULL,"
             " record TEXT NOT NULL, output TEXT, outcome TEXT NOT NULL, at TEXT NOT NULL);"
             // AP-FB-BC-002 Art. 3.3/4.5: a turn is durable state, not an open connection. Its state, its words,
             // its partial answer and its failure are its own row, so a dropped socket, a reload or a restart
             // resumes the same turn instead of asking the owner to send the message again.
             "CREATE TABLE IF NOT EXISTS turns(id TEXT PRIMARY KEY, state TEXT NOT NULL, text TEXT,"
             " image TEXT, reply TEXT, error TEXT, code TEXT, model TEXT, partial TEXT,"
             " attempts INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);"
             // AP-FB-BC-003 Art. 5 and 7.2: one row per tool invocation, carrying the model's own words before
             // and after it, the arguments, the real result and the audio report. The page, the audit and the
             // chime all read this one record, so a call cannot be visible in one place and silent in another.
             "CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT NOT NULL UNIQUE,"
             " turn TEXT, call_id TEXT, agent TEXT NOT NULL, assignment TEXT, tool TEXT NOT NULL,"
             " at TEXT NOT NULL, pre TEXT, args TEXT, status TEXT NOT NULL, result TEXT, post TEXT, audio TEXT,"
             " audio_kind TEXT, audio_end TEXT, audio_end_kind TEXT, audio_end_reason TEXT,"
             " audio_reason TEXT, recovery TEXT, civilian TEXT, feeling TEXT, feeling_family TEXT,"
             " feeling_end TEXT, feeling_end_family TEXT, updated_at TEXT NOT NULL);"
             // AP-FB-BC-003 Art. 4: a collaboration message from an identified agent, with its turn as the one
             // source of the reply. The reply is the DeepSeek model's own row; nothing here writes prose for it.
             "CREATE TABLE IF NOT EXISTS collab(id TEXT PRIMARY KEY, from_agent TEXT NOT NULL,"
             " to_agent TEXT NOT NULL, text TEXT NOT NULL, turn TEXT, at TEXT NOT NULL,"
             " origin_body TEXT, origin_controller TEXT, origin_evidence TEXT, speaker TEXT);"
             // FWCA-001-B: a steering instruction is an inbound user record for one running turn. It is not
             // an outbound response queue and it does not create a turn; the same turn applies it at its next
             // safe boundary. Its key makes a retry idempotent.
             "CREATE TABLE IF NOT EXISTS steering(id TEXT PRIMARY KEY, turn TEXT NOT NULL, at TEXT NOT NULL,"
             " text TEXT NOT NULL, digest TEXT NOT NULL, state TEXT NOT NULL, delivered_at TEXT, applied_at TEXT,"
             " request_digest TEXT, note TEXT);"
             // Accounts and sessions. A password is stored only as a scrypt hash. The session cookie's token is
             // stored only as a SHA-256 hash. A reset token is printed once by the operator and stored as a hash.
             // The old desk_codes table is kept so an older store's rows stay evidence, but nothing mints a code.
             "CREATE TABLE IF NOT EXISTS accounts(id INTEGER PRIMARY KEY AUTOINCREMENT,"
             " username TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,"
             " role TEXT NOT NULL DEFAULT 'civilian', status TEXT NOT NULL DEFAULT 'active',"
             " failed_attempts INTEGER NOT NULL DEFAULT 0, locked_until TEXT NOT NULL DEFAULT '',"
             " created_at TEXT NOT NULL, last_login_at TEXT NOT NULL DEFAULT '',"
             " signing_key TEXT NOT NULL DEFAULT '');"
                           "CREATE TABLE IF NOT EXISTS invites(token_hash TEXT PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE,"
              " created_at TEXT NOT NULL, expires_at TEXT NOT NULL, used_at TEXT NOT NULL DEFAULT '');"
              "CREATE TABLE IF NOT EXISTS reset_tokens(token_hash TEXT PRIMARY KEY, account_id INTEGER NOT NULL,"
              " created_at TEXT NOT NULL, expires_at TEXT NOT NULL, used_at TEXT NOT NULL DEFAULT '');"
             "CREATE TABLE IF NOT EXISTS desk_codes(code_hash TEXT PRIMARY KEY, caller TEXT NOT NULL,"
             " created_at TEXT NOT NULL, expires_at TEXT NOT NULL, used_at TEXT);"
                           "CREATE TABLE IF NOT EXISTS desk_sessions(token_hash TEXT PRIMARY KEY, caller TEXT NOT NULL,"
              " created_at TEXT NOT NULL, last_at TEXT NOT NULL, expires_at TEXT NOT NULL, revoked_at TEXT,"
              " account_id INTEGER NOT NULL DEFAULT 0);"
              "DROP TABLE IF EXISTS pending_keys;"
              "CREATE TABLE IF NOT EXISTS pending_keys(signing_key TEXT PRIMARY KEY, created_at TEXT NOT NULL);");
        // A turn now reports what it is doing, not only whether it is running (Art. 2.6). An older store keeps
        // its rows; the column is added once and stays empty for turns that already finished.
        exec(db, "ALTER TABLE turns ADD COLUMN phase TEXT");
        exec(db, "ALTER TABLE turns ADD COLUMN late_error TEXT");
        exec(db, "ALTER TABLE turns ADD COLUMN corrected TEXT");
        exec(db, "ALTER TABLE events ADD COLUMN audio_kind TEXT");
        exec(db, "ALTER TABLE events ADD COLUMN audio_end TEXT");
        exec(db, "ALTER TABLE events ADD COLUMN audio_end_kind TEXT");
        exec(db, "ALTER TABLE events ADD COLUMN audio_end_reason TEXT");
        // The civilian that performs an act and the affect reading it carries, per call (CIVILIANS.md §3.1:
        // "an actor with an id; its acts are records"; AFFECT.md is the vocabulary the feeling-wheel skill
        // carries). Two readings: one when the call starts, one when its result arrives.
        exec(db, "ALTER TABLE events ADD COLUMN civilian TEXT");
        exec(db, "ALTER TABLE events ADD COLUMN feeling TEXT");
        exec(db, "ALTER TABLE events ADD COLUMN feeling_family TEXT");
        exec(db, "ALTER TABLE events ADD COLUMN feeling_end TEXT");
        exec(db, "ALTER TABLE events ADD COLUMN feeling_end_family TEXT");
        exec(db, "ALTER TABLE collab ADD COLUMN origin_body TEXT");
        exec(db, "ALTER TABLE collab ADD COLUMN origin_controller TEXT");
        exec(db, "ALTER TABLE collab ADD COLUMN origin_evidence TEXT");
        exec(db, "ALTER TABLE collab ADD COLUMN speaker TEXT");
        // An older store predates the account id on a session row. Its rows keep their hash and caller, but a
        // session without an account is not a live desk session; the owner signs in again after the upgrade.
        exec(db, "ALTER TABLE desk_sessions ADD COLUMN account_id INTEGER NOT NULL DEFAULT 0");
        // One signing key per account, stored as base64 SPKI in accounts.signing_key. The old per-session
        // column is removed; it was a second copy of the same fact and no live route reads it.
        exec(db, "ALTER TABLE accounts ADD COLUMN signing_key TEXT NOT NULL DEFAULT ''");
        exec(db, "ALTER TABLE desk_sessions DROP COLUMN public_key");
        // A nonce is spent once. The row is the replay check, not a timestamp the client can choose.
        exec(db, "CREATE TABLE IF NOT EXISTS request_nonces(nonce TEXT PRIMARY KEY, at TEXT NOT NULL)");
    }
    sqlite3_close(db);
    return held;
}

// ---------------------------------------------------------------- accounts
// A password is never stored, logged or returned. scrypt (OpenSSL's EVP_PBE_scrypt) hashes it with a random
// 16-byte salt; the stored string names the cost so a later cost change can verify old rows and rehash them.
// The session table keeps only a SHA-256 of the cookie token, and the reset table keeps only a hash of a token
// the operator prints once.
static std::string hex_encode(const unsigned char* bytes, size_t length) {
    static const char* digits = "0123456789abcdef";
    std::string out;
    out.reserve(length * 2);
    for (size_t i = 0; i < length; ++i) {
        out += digits[bytes[i] >> 4];
        out += digits[bytes[i] & 15];
    }
    return out;
}

static int hex_value(unsigned char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static bool hex_decode(const std::string& text, std::vector<unsigned char>& out) {
    if (text.size() % 2 != 0) return false;
    out.clear();
    out.reserve(text.size() / 2);
    for (size_t i = 0; i < text.size(); i += 2) {
        int high = hex_value(static_cast<unsigned char>(text[i]));
        int low = hex_value(static_cast<unsigned char>(text[i + 1]));
        if (high < 0 || low < 0) return false;
        out.push_back(static_cast<unsigned char>((high << 4) | low));
    }
    return true;
}

static std::string path_escape(const std::string& value) {
    std::string out;
    out.reserve(value.size() + 16);
    for (char c : value) {
        switch (c) {
            case '&': out += "&amp;"; break;
            case '<': out += "&lt;"; break;
            case '>': out += "&gt;"; break;
            case '"': out += "&quot;"; break;
            case '\'': out += "&#39;"; break;
            default: out += c;
        }
    }
    return out;
}

static std::string password_hash(const std::string& password) {
    unsigned char salt[16] = {0};
    unsigned char digest[32] = {0};
    if (RAND_bytes(salt, sizeof(salt)) != 1) return {};
    if (EVP_PBE_scrypt(password.data(), password.size(), salt, sizeof(salt), 32768, 8, 1,
                       64ull * 1024 * 1024, digest, sizeof(digest)) != 1) return {};
    return "scrypt$32768$8$1$" + hex_encode(salt, sizeof(salt)) + "$" +
           hex_encode(digest, sizeof(digest));
}

static bool password_verify(const std::string& password, const std::string& stored) {
    std::vector<std::string> parts;
    size_t at = 0;
    while (true) {
        const size_t dollar = stored.find('$', at);
        parts.push_back(stored.substr(at, dollar == std::string::npos ? std::string::npos : dollar - at));
        if (dollar == std::string::npos) break;
        at = dollar + 1;
    }
    if (parts.size() != 6 || parts[0] != "scrypt") return false;
    char* end = nullptr;
    const long n = strtol(parts[1].c_str(), &end, 10);
    if (!end || *end) return false;
    const long r = strtol(parts[2].c_str(), &end, 10);
    if (!end || *end) return false;
    const long p = strtol(parts[3].c_str(), &end, 10);
    if (!end || *end) return false;
    if (n < 1024 || n > 1048576 || r < 1 || r > 32 || p < 1 || p > 16) return false;
    std::vector<unsigned char> salt, wanted;
    if (!hex_decode(parts[4], salt) || !hex_decode(parts[5], wanted)) return false;
    if (salt.size() < 8 || wanted.size() < 16 || wanted.size() > 64) return false;
    std::vector<unsigned char> derived(wanted.size());
    if (EVP_PBE_scrypt(password.data(), password.size(), salt.data(), salt.size(),
                       static_cast<uint64_t>(n), static_cast<uint64_t>(r), static_cast<uint64_t>(p),
                       64ull * 1024 * 1024, derived.data(), derived.size()) != 1) return false;
    return CRYPTO_memcmp(derived.data(), wanted.data(), wanted.size()) == 0;
}

struct Account {
    long long id = 0;
    std::string username, password_hash, role, status, locked_until, signing_key;
    int failed_attempts = 0;
};

static bool account_by_username(sqlite3* db, const std::string& username, Account& account) {
    sqlite3_stmt* q = nullptr;
    bool found = false;
    if (sqlite3_prepare_v2(db, "SELECT id, username, password_hash, role, status, failed_attempts,"
                               " locked_until, signing_key FROM accounts WHERE username = ?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, username.c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            account.id = sqlite3_column_int64(q, 0);
            account.username = column_text(q, 1);
            account.password_hash = column_text(q, 2);
            account.role = column_text(q, 3);
            account.status = column_text(q, 4);
            account.failed_attempts = sqlite3_column_int(q, 5);
            account.locked_until = column_text(q, 6);
            account.signing_key = column_text(q, 7);
            found = true;
        }
        sqlite3_finalize(q);
    }
    return found;
}

static bool username_ok(const std::string& name) {
    if (name.size() < 3 || name.size() > 32) return false;
    for (unsigned char c : name) {
        if (!(isalnum(c) || c == '.' || c == '_' || c == '-')) return false;
    }
    return true;
}

static bool session_create(sqlite3* db, long long account_id, const std::string& username,
                           std::string& token, std::string& expires) {
    unsigned char raw[32] = {0};
    if (RAND_bytes(raw, sizeof(raw)) != 1) return false;
    token = hex_encode(raw, sizeof(raw));
    expires = utc_iso_offset(30 * 86400);
    sqlite3_stmt* q = nullptr;
    bool held = false;
    if (sqlite3_prepare_v2(db, "INSERT INTO desk_sessions(token_hash, caller, created_at, last_at, expires_at,"
                               " revoked_at, account_id) VALUES(?,?,?,?,?,NULL,?)", -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso(), hash = sha256_hex(token);
        sqlite3_bind_text(q, 1, hash.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, username.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 5, expires.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 6, account_id);
        held = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    return held;
}

static bool session_user(const Request& request, Account& account) {
    const std::string token = cookie_value(request, "hearth_session");
    if (token.empty()) return false;
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    bool live = false;
    if (sqlite3_prepare_v2(db, "SELECT a.id, a.username, a.password_hash, a.role, a.status,"
                               " a.failed_attempts, a.locked_until, a.signing_key, s.expires_at, s.revoked_at"
                               " FROM desk_sessions s JOIN accounts a ON a.id = s.account_id"
                               " WHERE s.token_hash = ?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            account.id = sqlite3_column_int64(q, 0);
            account.username = column_text(q, 1);
            account.password_hash = column_text(q, 2);
            account.role = column_text(q, 3);
            account.status = column_text(q, 4);
            account.failed_attempts = sqlite3_column_int(q, 5);
            account.locked_until = column_text(q, 6);
            account.signing_key = column_text(q, 7);
            const std::string expires = column_text(q, 8);
            const std::string revoked = column_text(q, 9);
            live = account.status == "active" && (account.role == "owner" || account.role == "civilian") && revoked.empty() &&
                   expires > utc_iso();
        }
        sqlite3_finalize(q);
    }
    if (live && sqlite3_prepare_v2(db, "UPDATE desk_sessions SET last_at = ? WHERE token_hash = ?", -1, &q,
                                   nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return live;
}

static bool owner_session(const Request& request) {
    Account account;
    return session_user(request, account);
}

// The account's one signing key (base64 SPKI). A session with no key can read nothing that needs a signature;
// the account form binds the browser key at sign-up or sign-in, and the account keeps it across sessions.
static bool session_signing_key(const Request& request, std::string& signing_key, std::string& fingerprint) {
    const std::string token = cookie_value(request, "hearth_session");
    if (token.empty()) return false;
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT a.signing_key FROM desk_sessions s JOIN accounts a"
                               " ON a.id = s.account_id WHERE s.token_hash=? AND"
                               " COALESCE(s.revoked_at,'')=''", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) signing_key = column_text(q, 0);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    if (signing_key.empty()) return false;
    EVP_PKEY* key = public_key_from_spki_b64(signing_key);
    if (!key) return false;
    fingerprint = public_key_fingerprint(key);
    EVP_PKEY_free(key);
    return !fingerprint.empty();
}

// A life rotates its own signing key while its turn runs. The caller proves the key it holds by signing the
// request with it, and that is the whole authority: `verify_request` refuses any signature that is not the
// account's current key before this function is reached. The swap and its row are one transaction, so a reader
// never sees an account with no key, and the old fingerprint is written beside the new one rather than dropped.
static bool rotate_session_signing_key(const Request& request, const std::string& new_key,
                                       std::string& old_fingerprint, std::string& error) {
    const std::string token = cookie_value(request, "hearth_session");
    if (token.empty()) { error = "desk-signin-required"; return false; }
    sqlite3* db = db_open();
    if (!db) { error = "store-unavailable"; return false; }
    long long account_id = 0;
    std::string username, current;
    bool found = false;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT a.id, a.username, a.signing_key FROM desk_sessions s JOIN accounts a"
                               " ON a.id = s.account_id WHERE s.token_hash=? AND"
                               " COALESCE(s.revoked_at,'')=''", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            account_id = sqlite3_column_int64(q, 0);
            username = column_text(q, 1);
            current = column_text(q, 2);
            found = true;
        }
        sqlite3_finalize(q);
    }
    if (!found) { sqlite3_close(db); error = "desk-signin-required"; return false; }
    if (current == new_key) {
        // The same key named again is not a rotation and not an error: it answers with the fingerprint it holds.
        EVP_PKEY* held = public_key_from_spki_b64(current);
        if (held) { old_fingerprint = public_key_fingerprint(held); EVP_PKEY_free(held); }
        sqlite3_close(db);
        return true;
    }
    EVP_PKEY* before = public_key_from_spki_b64(current);
    if (before) { old_fingerprint = public_key_fingerprint(before); EVP_PKEY_free(before); }
    std::string new_fingerprint;
    EVP_PKEY* after = public_key_from_spki_b64(new_key);
    if (after) { new_fingerprint = public_key_fingerprint(after); EVP_PKEY_free(after); }
    exec(db, "BEGIN IMMEDIATE");
    bool swapped = false;
    if (sqlite3_prepare_v2(db, "UPDATE accounts SET signing_key=? WHERE id=? AND signing_key=?", -1, &q,
                           nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, new_key.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, account_id);
        sqlite3_bind_text(q, 3, current.c_str(), -1, SQLITE_TRANSIENT);
        swapped = sqlite3_step(q) == SQLITE_DONE && sqlite3_changes(db) > 0;
        sqlite3_finalize(q);
    }
    if (!swapped) {
        exec(db, "ROLLBACK");
        sqlite3_close(db);
        error = "signature-key-not-current";
        return false;
    }
    exec(db, "COMMIT");
    sqlite3_close(db);
    // The authority row is written after the swap commits, and carries both fingerprints and who asked.
    const std::string row = "{\"at\":\"" + utc_iso() + "\",\"code\":\"signing-key-rotated\",\"account\":\"" +
                            json_escape(username) + "\",\"old_fingerprint\":\"" + json_escape(old_fingerprint) +
                            "\",\"new_fingerprint\":\"" + json_escape(new_fingerprint) +
                            "\",\"surface\":\"/api/session/key/rotate\"}\n";
    append_file(g_data + "/key-rotations.jsonl", row);
    printf("%s", row.c_str());
    fflush(stdout);
    return true;
}

// One signing key per account. The key route is reachable before a session, like /sign-in and /sign-up:
// without a session cookie it stores a pending signing_key for 15 minutes and sets a pending cookie, with no
// session, no account and no authority. The account form that creates a session binds that key; on an account
// that already has a key, the same key is idempotent and a different key is refused by name as
// signing-key-already-registered. Every protected route after that still verifies the account key's signature.
static bool session_signing_key_set(const Request& request, const std::string& signing_key, std::string& error) {
    const std::string token = cookie_value(request, "hearth_session");
    sqlite3* db = db_open();
    if (!db) { error = "store-unavailable"; return false; }
    if (token.empty()) {
        sqlite3_stmt* q = nullptr;
        bool stored = false;
        if (sqlite3_prepare_v2(db, "INSERT OR REPLACE INTO pending_keys(signing_key, created_at)"
                                   " VALUES(?,?)", -1, &q, nullptr) == SQLITE_OK) {
            sqlite3_bind_text(q, 1, signing_key.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_text(q, 2, utc_iso().c_str(), -1, SQLITE_TRANSIENT);
            stored = sqlite3_step(q) == SQLITE_DONE;
            sqlite3_finalize(q);
        }
        exec(db, ("DELETE FROM pending_keys WHERE created_at < '" + utc_iso_offset(-900) + "'").c_str());
        sqlite3_close(db);
        if (!stored) error = "store-unavailable";
        return stored;
    }
    sqlite3_stmt* q = nullptr;
    long long account_id = 0;
    std::string current;
    bool found = false;
    if (sqlite3_prepare_v2(db, "SELECT a.id, a.signing_key FROM desk_sessions s JOIN accounts a"
                               " ON a.id = s.account_id WHERE s.token_hash=? AND"
                               " COALESCE(s.revoked_at,'')=''", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            account_id = sqlite3_column_int64(q, 0);
            current = column_text(q, 1);
            found = true;
        }
        sqlite3_finalize(q);
    }
    if (!found) { sqlite3_close(db); error = "desk-signin-required"; return false; }
    if (!current.empty()) {
        sqlite3_close(db);
        if (current == signing_key) return true;
        error = "signing-key-already-registered";
        return false;
    }
    bool held = false;
    if (sqlite3_prepare_v2(db, "UPDATE accounts SET signing_key=? WHERE id=? AND"
                               " COALESCE(signing_key,'')=''", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, signing_key.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, account_id);
        held = sqlite3_step(q) == SQLITE_DONE && sqlite3_changes(db) > 0;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return held;
}

// The pending row is the only key a sign-in or sign-up form may bind. The cookie carries the signing key
// itself; the row must be younger than 15 minutes. The account keeps the first key it is given.
static std::string pending_signing_key(sqlite3* db, const std::string& key) {
    if (key.empty()) return std::string();
    sqlite3_stmt* q = nullptr;
    std::string found;
    if (sqlite3_prepare_v2(db, "SELECT signing_key FROM pending_keys WHERE signing_key=? AND created_at>?",
                           -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, key.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, utc_iso_offset(-900).c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) found = column_text(q, 0);
        sqlite3_finalize(q);
    }
    return found;
}

static bool session_bind_pending_signing_key(sqlite3* db, const std::string& token,
                                             const std::string& pending_key) {
    const std::string signing_key = pending_signing_key(db, pending_key);
    if (signing_key.empty()) return false;
    sqlite3_stmt* q = nullptr;
    long long account_id = 0;
    std::string current;
    bool found = false;
    if (sqlite3_prepare_v2(db, "SELECT s.account_id, a.signing_key FROM desk_sessions s JOIN accounts a"
                               " ON a.id = s.account_id WHERE s.token_hash=?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            account_id = sqlite3_column_int64(q, 0);
            current = column_text(q, 1);
            found = true;
        }
        sqlite3_finalize(q);
    }
    if (!found) return false;
    bool bound = false;
    if (current.empty()) {
        if (sqlite3_prepare_v2(db, "UPDATE accounts SET signing_key=? WHERE id=? AND"
                                   " COALESCE(signing_key,'')=''", -1, &q, nullptr) == SQLITE_OK) {
            sqlite3_bind_text(q, 1, signing_key.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_int64(q, 2, account_id);
            bound = sqlite3_step(q) == SQLITE_DONE && sqlite3_changes(db) > 0;
            sqlite3_finalize(q);
        }
    } else {
        bound = current == signing_key;
    }
    if (bound && sqlite3_prepare_v2(db, "DELETE FROM pending_keys WHERE signing_key=?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, signing_key.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    return bound;
}

struct SignatureCheck { bool ok = true; int status = 200; std::string code, detail; };

// The request is signed over method, path, query and the exact body. The BLAKE3 of the body is the content
// identity the reply carries back; the Ed25519 signature is what the server verifies. The key is chosen by
// the route, never by a name in the body: a session key for a session, the bridge key for /api/collab, and
// the body key only for the one registration call that installs it.
static SignatureCheck verify_request(const Request& request, const std::string& body_signing_key) {
    SignatureCheck out;
    auto header = [&](const char* name) {
        auto found = request.headers.find(name);
        return found == request.headers.end() ? std::string() : found->second;
    };
    const std::string signature = header("x-basement-signature");
    const std::string stamp = header("x-basement-time");
    const std::string nonce = header("x-basement-nonce");
    const std::string key_header = header("x-basement-key");
    // The bridge key covers the whole collab surface, read and write: a row the bridge wrote is
    // one it can read back. Narrowing this to the exact POST path is what left a collab row
    // write-only (see the account gate below).
    const bool bridge = request.path.rfind("/api/collab", 0) == 0;
    std::string signing_key = body_signing_key, key_fp;
    EVP_PKEY* key = nullptr;
    if (!signing_key.empty()) {
        key = public_key_from_spki_b64(signing_key);
        if (!key) { out.ok = false; out.status = 400; out.code = "signature-key"; out.detail = "the public key is not a valid Ed25519 SPKI"; return out; }
        key_fp = public_key_fingerprint(key);
    } else if (bridge) {
        if (!g_bridge_key) { out.ok = false; out.status = 503; out.code = "bridge-key-absent"; out.detail = "no bridge public key at " + g_secret + "/bridge-public-key.pem"; return out; }
        key = g_bridge_key;
        key_fp = g_bridge_fingerprint;
    } else {
        if (!session_signing_key(request, signing_key, key_fp)) { out.ok = false; out.status = 401; out.code = "signature-required"; out.detail = "this account has no signing key; POST /api/session/key first"; return out; }
        key = public_key_from_spki_b64(signing_key);
        if (!key) { out.ok = false; out.status = 401; out.code = "signature-key"; out.detail = "the session key is not a valid Ed25519 SPKI"; return out; }
    }
    auto fail = [&](int status, const char* code, const std::string& detail) {
        if (key && key != g_bridge_key) EVP_PKEY_free(key);
        out.ok = false; out.status = status; out.code = code; out.detail = detail; return out;
    };
    if (signature.empty() || stamp.empty() || nonce.empty() || key_header.empty())
        return fail(401, "signature-required", "send X-Hearth-Signature, X-Hearth-Time, X-Hearth-Nonce and X-Hearth-Key");
    const long long when = atoll(stamp.c_str());
    if (when <= 0 || llabs(static_cast<long long>(time(nullptr)) - when) > 300)
        return fail(401, "signature-stale", "the request time is outside 300 seconds");
    if (key_header != key_fp)
        return fail(401, "signature-key", "X-Hearth-Key does not name the key that must sign this request");
    if (nonce.size() < 16 || nonce.size() > 128)
        return fail(401, "signature-nonce", "the nonce must be 16 to 128 characters");
    sqlite3* db = db_open();
    if (!db) return fail(503, "store-unavailable", "the nonce store cannot be opened");
    sqlite3_stmt* q = nullptr;
    bool replay = true;
    if (sqlite3_prepare_v2(db, "INSERT OR IGNORE INTO request_nonces(nonce, at) VALUES(?,?)", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, nonce.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, utc_iso().c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        replay = sqlite3_changes(db) == 0;
        sqlite3_finalize(q);
    }
    exec(db, ("DELETE FROM request_nonces WHERE at < '" + utc_iso_offset(-600) + "'").c_str());
    sqlite3_close(db);
    if (replay) return fail(401, "signature-replay", "this nonce was already used");
    const std::string canonical = request.method + "\n" + request.path + "\n" + request.query + "\n" + request.body;
    if (!ed25519_verify(canonical, signature, key))
        return fail(401, bridge ? "response-unsigned" : "signature-invalid", "the Ed25519 signature does not verify over the request");
    if (key && key != g_bridge_key) EVP_PKEY_free(key);
    out.ok = true;
    return out;
}

static bool sign_reply(const Reply& reply, std::string& digest, std::string& signature) {
    digest = blake3_hex(reply.body);
    const std::string canonical = std::to_string(reply.status) + "\n" + reply.type + "\n" + reply.body;
    return ed25519_sign(canonical, signature);
}

static bool needs_signature(const Request& request) {
    if (request.method == "GET" && request.path.rfind("/api/", 0) != 0) return false;
    if (request.method == "GET" && request.path == "/api/refuse") return false;
    if (request.method == "POST" && (request.path == "/sign-in" || request.path == "/sign-up" ||
                                     request.path == "/reset" || request.path == "/api/signout")) return false;
    return true;
}

static int issue_reset(const std::string& username) {
    if (!file_present(db_path())) {
        printf("refused: store-absent %s\n", db_path().c_str());
        return 1;
    }
    sqlite3* db = db_open();
    if (!db) {
        printf("refused: store-unavailable %s\n", db_path().c_str());
        return 1;
    }
    Account account;
    if (!account_by_username(db, username, account)) {
        sqlite3_close(db);
        printf("refused: account-absent %s\n", username.c_str());
        return 1;
    }
    if (account.status == "disabled") {
        sqlite3_close(db);
        printf("refused: account-disabled %s\n", account.username.c_str());
        return 1;
    }
    unsigned char raw[32] = {0};
    if (RAND_bytes(raw, sizeof(raw)) != 1) {
        sqlite3_close(db);
        printf("refused: random-absent\n");
        return 1;
    }
    const std::string token = hex_encode(raw, sizeof(raw));
    const std::string at = utc_iso(), expires = utc_iso_offset(15 * 60);
    sqlite3_stmt* q = nullptr;
    bool held = false;
    if (sqlite3_prepare_v2(db, "INSERT INTO reset_tokens(token_hash, account_id, created_at, expires_at, used_at)"
                               " VALUES(?,?,?,?,'')", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, account.id);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, expires.c_str(), -1, SQLITE_TRANSIENT);
        held = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    if (!held) {
        printf("refused: reset-token-unwritable\n");
        return 1;
    }
    printf("reset token for %s (valid 15 minutes, works once):\n%s\n", account.username.c_str(), token.c_str());
    return 0;
}

static std::string lower_copy(std::string value) {
    std::transform(value.begin(), value.end(), value.begin(),
                   [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
    return value;
}

// Invites store only the SHA-256 of a 32-byte random token. The token prints once at add time and
// the database keeps no copy, so a list can name a person and an expiry but never recover a code.
static int issue_invite(const std::string& raw_name) {
    const std::string name = trim(raw_name);
    if (!username_ok(name)) {
        printf("{\"held\":false,\"refusal\":\"invite-name-invalid\",\"detail\":\"name needs 3 to 32 letters, numbers, dots, dashes or underscores\"}\n");
        return 1;
    }
    if (!store_init()) {
        printf("{\"held\":false,\"refusal\":\"store-unavailable\",\"detail\":\"%s\"}\n", json_escape(db_path()).c_str());
        return 1;
    }
    unsigned char raw[32] = {0};
    if (RAND_bytes(raw, sizeof(raw)) != 1) {
        printf("{\"held\":false,\"refusal\":\"random-absent\"}\n");
        return 1;
    }
    std::string token = base64_encode(std::string(reinterpret_cast<char*>(raw), sizeof(raw)));
    std::replace(token.begin(), token.end(), '+', '-');
    std::replace(token.begin(), token.end(), '/', '_');
    while (!token.empty() && token.back() == '=') token.pop_back();
    const std::string hash = sha256_hex(token);
    const std::string at = utc_iso(), expires = utc_iso_offset(72 * 3600);
    sqlite3* db = db_open();
    if (!db) {
        printf("{\"held\":false,\"refusal\":\"store-unavailable\"}\n");
        return 1;
    }
    sqlite3_stmt* q = nullptr;
    bool held = false;
    if (sqlite3_prepare_v2(db, "INSERT INTO invites(token_hash, name, created_at, expires_at, used_at)"
                               " VALUES(?,?,?,?,'')", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, hash.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, name.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, expires.c_str(), -1, SQLITE_TRANSIENT);
        held = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    if (!held) {
        printf("{\"held\":false,\"refusal\":\"invite-unwritable\"}\n");
        return 1;
    }
    printf("{\"held\":true,\"name\":\"%s\",\"created_at\":\"%s\",\"expires_at\":\"%s\",\"hours\":72,"
           "\"single_use\":true,\"token\":\"%s\",\"path\":\"/sign-up?invite=%s\"}\n",
           json_escape(name).c_str(), at.c_str(), expires.c_str(), token.c_str(), token.c_str());
    return 0;
}

static int list_invites() {
    if (!store_init()) {
        printf("{\"held\":false,\"refusal\":\"store-unavailable\",\"detail\":\"%s\"}\n", json_escape(db_path()).c_str());
        return 1;
    }
    sqlite3* db = db_open();
    if (!db) {
        printf("{\"held\":false,\"refusal\":\"store-unavailable\"}\n");
        return 1;
    }
    const std::string now = utc_iso();
    std::string body = "{\"held\":true,\"now\":\"" + now + "\",\"invites\":[";
    bool first = true;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT name, created_at, expires_at FROM invites"
                               " WHERE used_at='' AND expires_at > ? ORDER BY expires_at", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, now.c_str(), -1, SQLITE_TRANSIENT);
        while (sqlite3_step(q) == SQLITE_ROW) {
            if (!first) body += ",";
            first = false;
            body += "{\"name\":\"" + json_escape(column_text(q, 0)) + "\",\"created_at\":\"" +
                    json_escape(column_text(q, 1)) + "\",\"expires_at\":\"" +
                    json_escape(column_text(q, 2)) + "\"}";
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    body += "]}";
    printf("%s\n", body.c_str());
    return 0;
}

static const char* kPlaneNames[] = {"working", "episodic", "semantic", "procedural", "social",
                                    "autobiographical"};

static bool plane_known(const std::string& plane) {
    for (const char* name : kPlaneNames) {
        if (plane == name) return true;
    }
    return false;
}

static std::string plane_names_json() {
    std::string out = "[";
    for (size_t i = 0; i < sizeof(kPlaneNames) / sizeof(kPlaneNames[0]); ++i) {
        if (i) out += ",";
        out += "\"" + std::string(kPlaneNames[i]) + "\"";
    }
    return out + "]";
}

// One write path, one row, one digest per plane. The digest covers the plane name and the row, so a row
// that was moved between planes cannot keep its identity.
static bool plane_write(const std::string& plane, const std::string& key, const std::string& body,
                        const std::string& outcome, std::string& digest) {
    if (!plane_known(plane)) return false;
    sqlite3* db = db_open();
    if (!db) return false;
    const std::string at = utc_iso();
    digest = "sha256:" +
             sha256_hex(at + "|" + plane + "|" + key + "|" + body + "|" + outcome + "|" + agent_id());
    const bool episodic = plane == "episodic";
    const std::string sql = "INSERT OR REPLACE INTO plane_" + plane +
                            (episodic ? "(subject, body, outcome, at, digest) VALUES(?,?,?,?,?)"
                                      : "(key, body, at, digest) VALUES(?,?,?,?)");
    sqlite3_stmt* stmt = nullptr;
    bool ok = sqlite3_prepare_v2(db, sql.c_str(), -1, &stmt, nullptr) == SQLITE_OK;
    if (ok) {
        int column = 1;
        sqlite3_bind_text(stmt, column++, key.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, column++, body.c_str(), -1, SQLITE_TRANSIENT);
        if (episodic) sqlite3_bind_text(stmt, column++, outcome.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, column++, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, column++, digest.c_str(), -1, SQLITE_TRANSIENT);
        ok = sqlite3_step(stmt) == SQLITE_DONE;
        sqlite3_finalize(stmt);
    }
    sqlite3_close(db);
    return ok;
}

static std::string plane_read(const std::string& plane, size_t limit) {
    sqlite3* db = db_open();
    if (!db) return "[]";
    const bool episodic = plane == "episodic";
    const std::string sql = std::string("SELECT ") +
                            (episodic ? "subject, body, outcome, at, digest" : "key, body, at, digest") +
                            " FROM plane_" + plane + " ORDER BY rowid DESC LIMIT ?";
    sqlite3_stmt* stmt = nullptr;
    std::string out = "[";
    if (sqlite3_prepare_v2(db, sql.c_str(), -1, &stmt, nullptr) == SQLITE_OK) {
        sqlite3_bind_int64(stmt, 1, static_cast<sqlite3_int64>(limit));
        bool first = true;
        while (sqlite3_step(stmt) == SQLITE_ROW) {
            auto text = [&](int column) -> std::string {
                const unsigned char* value = sqlite3_column_text(stmt, column);
                return value ? reinterpret_cast<const char*>(value) : "";
            };
            const std::string key = text(0), body = text(1);
            const std::string outcome = episodic ? text(2) : "";
            const std::string at = text(episodic ? 3 : 2), digest = text(episodic ? 4 : 3);
            if (!first) out += ",";
            out += "{\"key\":\"" + json_escape(key) + "\",\"body\":\"" + json_escape(body) + "\"" +
                   (episodic ? ",\"outcome\":\"" + json_escape(outcome) + "\"" : "") +
                   ",\"at\":\"" + json_escape(at) + "\",\"digest\":\"" + json_escape(digest) + "\"}";
            first = false;
        }
        sqlite3_finalize(stmt);
    }
    sqlite3_close(db);
    return out + "]";
}

static std::vector<std::string> history_rows(size_t limit) {
    std::vector<std::string> rows;
    sqlite3* db = db_open();
    if (!db) return rows;
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT at, role, content, model, request_id, origin FROM messages"
                               " ORDER BY id DESC LIMIT ?", -1, &stmt, nullptr) == SQLITE_OK) {
        sqlite3_bind_int64(stmt, 1, static_cast<sqlite3_int64>(limit));
        while (sqlite3_step(stmt) == SQLITE_ROW) {
            auto text = [&](int column) -> std::string {
                const unsigned char* value = sqlite3_column_text(stmt, column);
                return value ? std::string(reinterpret_cast<const char*>(value)) : std::string();
            };
            std::string row = "{\"at\":\"" + json_escape(text(0)) + "\",\"role\":\"" +
                              json_escape(text(1)) + "\",\"content\":\"" + json_escape(text(2)) + "\"";
            std::string model = text(3), request_id = text(4), origin = text(5);
            if (!model.empty()) row += ",\"model\":\"" + json_escape(model) + "\"";
            if (!request_id.empty()) row += ",\"request_id\":\"" + json_escape(request_id) + "\"";
            if (!origin.empty()) row += ",\"origin\":\"" + json_escape(origin) + "\"";
            row += "}";
            rows.push_back(row);
        }
        sqlite3_finalize(stmt);
    }
    sqlite3_close(db);
    std::reverse(rows.begin(), rows.end());
    return rows;
}

// A resend must not store the same turn twice (AP-FB-BC-002 Art. 4.4). The message list carries no client id,
// so identity is the words: if the newest stored row is a user row with exactly this text, the previous attempt
// is still the one that never landed and this send is its retry, not a second message.
static bool repeats_pending_user_row(const std::string& text) {
    std::vector<std::string> newest = history_rows(1);
    if (newest.empty()) return false;
    std::string role, content;
    if (!json_field(newest[0], "role", role) || !json_field(newest[0], "content", content)) return false;
    return role == "user" && content == text;
}

static void store_row(const char* role, const std::string& content,
                      const std::string& model = std::string(),
                      const std::string& request_id = std::string(),
                      const std::string& explicit_origin) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "INSERT INTO messages(at, role, content, model, request_id, agent_id, digest,"
                               " origin) VALUES(?,?,?,?,?,?,?,?)", -1, &stmt, nullptr) == SQLITE_OK) {
        std::string at = utc_iso();
        std::string id = agent_id();
        std::string origin = explicit_origin.empty()
                                  ? (std::string(role) == "user" ? "owner" : role)
                                  : explicit_origin;
        std::string digest = "sha256:" + sha256_hex(at + "|" + role + "|" + content + "|" + model + "|" +
                                                    request_id + "|" + id);
        sqlite3_bind_text(stmt, 1, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 2, role, -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 3, content.c_str(), -1, SQLITE_TRANSIENT);
        if (model.empty()) sqlite3_bind_null(stmt, 4);
        else sqlite3_bind_text(stmt, 4, model.c_str(), -1, SQLITE_TRANSIENT);
        if (request_id.empty()) sqlite3_bind_null(stmt, 5);
        else sqlite3_bind_text(stmt, 5, request_id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 6, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 7, digest.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 8, origin.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(stmt);
        sqlite3_finalize(stmt);
    }
    sqlite3_close(db);
}

static void store_clear() {
    sqlite3* db = db_open();
    if (!db) return;
    exec(db, "DELETE FROM messages");
    sqlite3_close(db);
}

static std::string read_key() {
    std::string key;
    if (!read_file(key_path(), key)) return "";
    return trim(key);
}

// ---------------------------------------------------------------- upstream, over OpenSSL
static bool deepseek_call(const std::string& key, const std::string& request_json,
                          std::string& body, int& status, std::string& error) {
    SSL_CTX* context = SSL_CTX_new(TLS_client_method());
    if (!context) { error = "tls-client-context"; return false; }
    SSL_CTX_set_min_proto_version(context, TLS1_2_VERSION);
    SSL_CTX_set_default_verify_paths(context);
    SSL_CTX_set_verify(context, SSL_VERIFY_PEER, nullptr);

    int raw = socket(AF_INET, SOCK_STREAM, 0);
    if (raw < 0) { SSL_CTX_free(context); error = "upstream-socket"; return false; }
    struct addrinfo hints {};
    hints.ai_family = AF_INET;
    hints.ai_socktype = SOCK_STREAM;
    struct addrinfo* found = nullptr;
    std::string port_text = std::to_string(g_upstream_port);
    if (getaddrinfo(kUpstreamHost, port_text.c_str(), &hints, &found) != 0 || !found) {
        close(raw);
        SSL_CTX_free(context);
        error = "upstream-resolve";
        return false;
    }
    bool connected = connect(raw, found->ai_addr, found->ai_addrlen) == 0;
    freeaddrinfo(found);
    if (!connected) { close(raw); SSL_CTX_free(context); error = "upstream-connect"; return false; }

    struct timeval timeout {};
    timeout.tv_sec = 240;
    setsockopt(raw, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout));
    timeout.tv_sec = 15;
    setsockopt(raw, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout));

    SSL* tls = SSL_new(context);
    SSL_set_tlsext_host_name(tls, kUpstreamHost);
    SSL_set1_host(tls, kUpstreamHost);
    SSL_set_fd(tls, raw);
    if (SSL_connect(tls) != 1) {
        SSL_free(tls);
        close(raw);
        SSL_CTX_free(context);
        error = "upstream-tls";
        return false;
    }
    // The key was trimmed when read, so it cannot carry a header break into this block.
    std::string head = "POST " + std::string(kUpstreamPath) + " HTTP/1.1\r\nHost: " +
                       std::string(kUpstreamHost) + "\r\nContent-Type: application/json\r\n" +
                       "Authorization: Bearer " + key + "\r\nContent-Length: " +
                       std::to_string(request_json.size()) + "\r\nConnection: close\r\n\r\n";
    std::string wire = head + request_json;
    size_t sent = 0;
    while (sent < wire.size()) {
        int written = SSL_write(tls, wire.data() + sent, static_cast<int>(wire.size() - sent));
        if (written <= 0) {
            SSL_free(tls);
            close(raw);
            SSL_CTX_free(context);
            error = "upstream-send";
            return false;
        }
        sent += static_cast<size_t>(written);
    }
    std::string answer;
    char buffer[16384];
    for (;;) {
        int read = SSL_read(tls, buffer, sizeof(buffer));
        if (read <= 0) break;
        answer.append(buffer, static_cast<size_t>(read));
        if (answer.size() > 4 * 1024 * 1024) break;
    }
    SSL_shutdown(tls);
    SSL_free(tls);
    close(raw);
    SSL_CTX_free(context);

    size_t header_end = answer.find("\r\n\r\n");
    if (header_end == std::string::npos) { error = "upstream-response"; return false; }
    status = atoi(answer.substr(answer.find(' ') + 1).c_str());
    size_t chunked = answer.find("Transfer-Encoding: chunked");
    size_t payload_at = header_end + 4;
    if (chunked != std::string::npos && chunked < header_end) {
        // Dechunk: the length is hex, then the bytes, then a CRLF.
        std::string decoded;
        size_t at = payload_at;
        while (at < answer.size()) {
            size_t line_end = answer.find("\r\n", at);
            if (line_end == std::string::npos) break;
            unsigned long length = strtoul(answer.substr(at, line_end - at).c_str(), nullptr, 16);
            if (length == 0) break;
            if (line_end + 2 + length > answer.size()) break;
            decoded.append(answer, line_end + 2, length);
            at = line_end + 2 + length + 2;
        }
        body = decoded;
        return true;
    }
    body = answer.substr(payload_at);
    return true;
}

// The same call, read as it arrives. The upstream request is identical except for `stream:true`; the difference
// is the read discipline: headers are parsed as soon as they land, chunked transfer is decoded incrementally,
// and each complete `data:` line is handed to the caller before the next byte is read. Every byte still comes
// over the same verified TLS socket to the same host, and the assembled result is handed back in the same shape
// the non-streaming path produces, so the tool executor and its guards are untouched.
static bool deepseek_stream_call(const std::string& key, const std::string& request_json,
                                 std::string& body, int& status, std::string& error,
                                 const std::function<void(const std::string&)>& on_event) {
    SSL_CTX* context = SSL_CTX_new(TLS_client_method());
    if (!context) { error = "tls-client-context"; return false; }
    SSL_CTX_set_min_proto_version(context, TLS1_2_VERSION);
    SSL_CTX_set_default_verify_paths(context);
    SSL_CTX_set_verify(context, SSL_VERIFY_PEER, nullptr);

    int raw = socket(AF_INET, SOCK_STREAM, 0);
    if (raw < 0) { SSL_CTX_free(context); error = "upstream-socket"; return false; }
    struct addrinfo hints {};
    hints.ai_family = AF_INET;
    hints.ai_socktype = SOCK_STREAM;
    struct addrinfo* found = nullptr;
    std::string port_text = std::to_string(g_upstream_port);
    if (getaddrinfo(kUpstreamHost, port_text.c_str(), &hints, &found) != 0 || !found) {
        close(raw);
        SSL_CTX_free(context);
        error = "upstream-resolve";
        return false;
    }
    bool connected = connect(raw, found->ai_addr, found->ai_addrlen) == 0;
    freeaddrinfo(found);
    if (!connected) { close(raw); SSL_CTX_free(context); error = "upstream-connect"; return false; }

    struct timeval timeout {};
    timeout.tv_sec = 240;
    setsockopt(raw, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout));
    timeout.tv_sec = 15;
    setsockopt(raw, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout));

    SSL* tls = SSL_new(context);
    SSL_set_tlsext_host_name(tls, kUpstreamHost);
    SSL_set1_host(tls, kUpstreamHost);
    SSL_set_fd(tls, raw);
    if (SSL_connect(tls) != 1) {
        SSL_free(tls);
        close(raw);
        SSL_CTX_free(context);
        error = "upstream-tls";
        return false;
    }
    std::string head = "POST " + std::string(kUpstreamPath) + " HTTP/1.1\r\nHost: " +
                       std::string(kUpstreamHost) + "\r\nContent-Type: application/json\r\n" +
                       "Accept: text/event-stream\r\n" +
                       "Authorization: Bearer " + key + "\r\nContent-Length: " +
                       std::to_string(request_json.size()) + "\r\nConnection: close\r\n\r\n";
    std::string wire = head + request_json;
    size_t sent = 0;
    while (sent < wire.size()) {
        int written = SSL_write(tls, wire.data() + sent, static_cast<int>(wire.size() - sent));
        if (written <= 0) {
            SSL_free(tls);
            close(raw);
            SSL_CTX_free(context);
            error = "upstream-send";
            return false;
        }
        sent += static_cast<size_t>(written);
    }

    std::string raw_bytes;   // headers and body as they arrive, for the status line
    bool have_head = false, chunked = false;
    std::string pending;     // undecoded body bytes
    std::string decoded;     // decoded bytes not yet split into lines
    std::string whole;       // every decoded byte, kept so a plain 200 can be read instead of dropped
    size_t remaining = 0;    // bytes left in the current chunk
    bool skip_crlf = false;
    bool saw_data = false;   // whether any `data:` line arrived; false means a whole reply, not a stream

    char buffer[16384];
    for (;;) {
        int read = SSL_read(tls, buffer, sizeof(buffer));
        if (read <= 0) break;
        raw_bytes.append(buffer, static_cast<size_t>(read));
        if (!have_head) {
            size_t header_end = raw_bytes.find("\r\n\r\n");
            if (header_end == std::string::npos) {
                if (raw_bytes.size() > 1024 * 1024) break;
                continue;
            }
            status = atoi(raw_bytes.substr(raw_bytes.find(' ') + 1).c_str());
            size_t at = raw_bytes.find("Transfer-Encoding: chunked");
            chunked = at != std::string::npos && at < header_end;
            have_head = true;
            pending = raw_bytes.substr(header_end + 4);
        } else {
            pending.append(buffer, static_cast<size_t>(read));
        }
        if (status != 200) continue;
        if (chunked) {
            size_t at = 0;
            for (;;) {
                if (skip_crlf) {
                    if (pending.size() < at + 2) break;
                    at += 2;
                    skip_crlf = false;
                }
                if (remaining == 0) {
                    size_t line_end = pending.find("\r\n", at);
                    if (line_end == std::string::npos) break;
                    remaining = strtoul(pending.substr(at, line_end - at).c_str(), nullptr, 16);
                    at = line_end + 2;
                    if (remaining == 0) break;
                }
                size_t have = pending.size() - at;
                if (have == 0) break;
                size_t take = std::min(have, remaining);
                decoded.append(pending, at, take);
                at += take;
                remaining -= take;
                if (remaining == 0) skip_crlf = true;
            }
            pending.erase(0, at);
        } else {
            decoded.append(pending);
            pending.clear();
        }
        for (;;) {
            size_t newline = decoded.find('\n');
            if (newline == std::string::npos) break;
            std::string line = decoded.substr(0, newline);
            decoded.erase(0, newline + 1);
            if (!line.empty() && line.back() == '\r') line.pop_back();
            whole.append(line);
            whole.push_back('\n');
            if (line.rfind("data:", 0) != 0) continue;
            std::string payload = line.substr(5);
            while (!payload.empty() && payload[0] == ' ') payload.erase(0, 1);
            if (payload.empty() || payload == "[DONE]") continue;
            saw_data = true;
            on_event(payload);
        }
    }
    SSL_shutdown(tls);
    SSL_free(tls);
    close(raw);
    SSL_CTX_free(context);

    if (!have_head) { error = "upstream-response"; return false; }
    if (status == 200 && !saw_data) {
        // Some 200s arrive as one whole JSON reply rather than an event stream — the provider sometimes answers a
        // stream request non-streamed. Without this the body were dropped and the turn ended "model-response-
        // unusable" on a message that was complete (turns t-a9c26825eff5b53dee and t-0f6ac0b89d19c6174e,
        // 2026-12-10). Handing the bytes up lets the normal parser read the message.
        body = trim(whole);
    }
    if (status != 200) {
        // A refusal is never streamed: it arrives as one JSON body, and the caller's admission retry reads it.
        std::string answer = raw_bytes;
        size_t header_end = answer.find("\r\n\r\n");
        if (header_end == std::string::npos) { error = "upstream-response"; return false; }
        size_t at = answer.find("Transfer-Encoding: chunked");
        std::string payload = answer.substr(header_end + 4);
        if (at != std::string::npos && at < header_end) {
            std::string plain;
            size_t cursor = 0;
            while (cursor < payload.size()) {
                size_t line_end = payload.find("\r\n", cursor);
                if (line_end == std::string::npos) break;
                unsigned long length = strtoul(payload.substr(cursor, line_end - cursor).c_str(), nullptr, 16);
                if (length == 0 || line_end + 2 + length > payload.size()) break;
                plain.append(payload, line_end + 2, length);
                cursor = line_end + 2 + length + 2;
            }
            body = plain;
        } else {
            body = payload;
        }
    }
    return true;
}

// The harness acts on the machine it runs on. These are the tool definitions sent upstream; the
// server executes them as root on the Debian host, so the assistant can read, write and run anything
// there — including this server's own source, its unit file and its binary — instead of telling the
// owner it has no access. Every call is stored as a row with its own digest.
static const char* kToolsJson =
    "[{\"type\":\"function\",\"function\":{\"name\":\"sh\",\"description\":\"Run a shell command "
    "on the Debian host as root through bash (60s limit, stdout and stderr together). Use it for the "
    "machine: packages, services, files, logs, git, builds, the CUA display.\",\"parameters\":{\"type\":\"object\","
    "\"properties\":{\"command\":{\"type\":\"string\"}},\"required\":[\"command\"]}}},"
    "{\"type\":\"function\",\"function\":{\"name\":\"read_file\",\"description\":\"Read a text file on "
    "the Debian host.\",\"parameters\":{\"type\":\"object\",\"properties\":{\"path\":{\"type\":\"string\"},"
    "\"limit\":{\"type\":\"number\"}},\"required\":[\"path\"]}}},"
    "{\"type\":\"function\",\"function\":{\"name\":\"write_file\",\"description\":\"Write a text file "
    "on the Debian host, creating its parent directory.\",\"parameters\":{\"type\":\"object\","
    "\"properties\":{\"path\":{\"type\":\"string\"},\"content\":{\"type\":\"string\"}},"
    "\"required\":[\"path\",\"content\"]}}},"
    "{\"type\":\"function\",\"function\":{\"name\":\"desktop\",\"description\":\"Run a shell command "
    "on the owner's Windows machine. That shell is the desktop's own WSL, so the drives are at /mnt/c, "
    "/mnt/d and /mnt/f, and Windows programs run from it (cmd.exe /c, powershell.exe -NoProfile -Command). "
    "Reaches the desktop through the reverse tunnel on 127.0.0.1:2222.\",\"parameters\":{\"type\":\"object\","
    "\"properties\":{\"command\":{\"type\":\"string\"}},\"required\":[\"command\"]}}}]" ;

static const char* kToolPreamble =
    "You can act on this machine through the tools in this request: sh, read_file, write_file, list_dir, "
    "edit_file and desktop. The "
    "host is Debian, you are root, and the whole machine is yours to inspect and change, including "
    "this harness's own source under /srv/hearth/server/posix, its unit file and its binary. "
    "Every call is recorded. Use the tools instead of asking the owner to run something for you. The "
    "desktop tool runs commands on the owner's Windows machine, where the drives are /mnt/c, /mnt/d and "
    "/mnt/f and where powershell.exe and cmd.exe are available. "
    "Say what you are doing around each call: before a call, one short sentence that says what you are about "
    "to do and why; after the result returns, one short sentence that says what it means before you call "
    "another tool or answer. The "
    "harness shows those sentences and plays one chime for each call.";

// A small JSON reader is enough here: the response carries choices[0].message with an optional
// tool_calls array whose function.arguments is itself a JSON string.
struct Jv {
    char t = 'n';  // 's' string, 'o' object, 'a' array, 'n' other
    std::string s;
    std::vector<std::pair<std::string, Jv>> o;
    std::vector<Jv> a;
    const Jv* get(const std::string& key) const {
        for (const auto& kv : o)
            if (kv.first == key) return &kv.second;
        return nullptr;
    }
};

static void jskip(const std::string& b, size_t& i) {
    while (i < b.size() && (b[i] == ' ' || b[i] == '\t' || b[i] == '\n' || b[i] == '\r')) ++i;
}

static bool jstring(const std::string& b, size_t& i, std::string& out) {
    if (i >= b.size() || b[i] != '"') return false;
    ++i;
    out.clear();
    while (i < b.size()) {
        char c = b[i++];
        if (c == '"') return true;
        if (c != '\\') { out += c; continue; }
        if (i >= b.size()) return false;
        char e = b[i++];
        if (e == 'n') out += '\n';
        else if (e == 't') out += '\t';
        else if (e == 'r') out += '\r';
        else if (e == 'b') out += '\b';
        else if (e == 'f') out += '\f';
        else if (e == 'u') {
            if (i + 4 > b.size()) return false;
            unsigned code = strtoul(b.substr(i, 4).c_str(), nullptr, 16);
            i += 4;
            if (code < 0x80) out += static_cast<char>(code);
            else if (code < 0x800) {
                out += static_cast<char>(0xC0 | (code >> 6));
                out += static_cast<char>(0x80 | (code & 0x3F));
            } else {
                out += static_cast<char>(0xE0 | (code >> 12));
                out += static_cast<char>(0x80 | ((code >> 6) & 0x3F));
                out += static_cast<char>(0x80 | (code & 0x3F));
            }
        } else out += e;
    }
    return false;
}

static bool jparse(const std::string& b, size_t& i, Jv& v);

static bool jarray(const std::string& b, size_t& i, Jv& v) {
    v.t = 'a';
    ++i;
    jskip(b, i);
    if (i < b.size() && b[i] == ']') { ++i; return true; }
    while (i < b.size()) {
        Jv child;
        if (!jparse(b, i, child)) return false;
        v.a.push_back(std::move(child));
        jskip(b, i);
        if (i < b.size() && b[i] == ',') { ++i; continue; }
        if (i < b.size() && b[i] == ']') { ++i; return true; }
        return false;
    }
    return false;
}

static bool jobject(const std::string& b, size_t& i, Jv& v) {
    v.t = 'o';
    ++i;
    jskip(b, i);
    if (i < b.size() && b[i] == '}') { ++i; return true; }
    while (i < b.size()) {
        std::string key;
        jskip(b, i);
        if (!jstring(b, i, key)) return false;
        jskip(b, i);
        if (i >= b.size() || b[i] != ':') return false;
        ++i;
        Jv child;
        if (!jparse(b, i, child)) return false;
        v.o.emplace_back(key, std::move(child));
        jskip(b, i);
        if (i < b.size() && b[i] == ',') { ++i; continue; }
        if (i < b.size() && b[i] == '}') { ++i; return true; }
        return false;
    }
    return false;
}

static bool jparse(const std::string& b, size_t& i, Jv& v) {
    jskip(b, i);
    if (i >= b.size()) return false;
    if (b[i] == '"') { v.t = 's'; return jstring(b, i, v.s); }
    if (b[i] == '{') return jobject(b, i, v);
    if (b[i] == '[') return jarray(b, i, v);
    v.t = 'n';
    size_t from = i;
    while (i < b.size() && b[i] != ',' && b[i] != '}' && b[i] != ']' && b[i] != ' ' && b[i] != '\n') ++i;
    v.s = b.substr(from, i - from);
    return true;
}

// The tool surface, in the order it is sent. list_dir and edit_file are appended here rather than added to
// the escaped literal above; the pair goes in before the closing bracket and /health reads its names back
// out of this same string, so a build cannot advertise a capability it does not send.
static std::string tools_json() {
    static const std::string extra = R"TOOLS(,{"type":"function","function":{"name":"list_dir","description":"List a directory on the Debian host. A directory is shown with a trailing slash.","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},{"type":"function","function":{"name":"edit_file","description":"Replace one exact string in a text file on the Debian host, once. Use this to change code instead of rewriting the whole file.","parameters":{"type":"object","properties":{"path":{"type":"string"},"find":{"type":"string"},"replace":{"type":"string"}},"required":["path","find","replace"]}}},{"type":"function","function":{"name":"deploy","description":"Build this harness from its own source, stage the binary and let the harness install it and restart itself after the current turn's answer is stored. Use this to repair the harness instead of restarting it by hand.","parameters":{"type":"object","properties":{"reason":{"type":"string"}},"required":[]}}})TOOLS";
    std::string base(kToolsJson);
    const size_t close = base.find_last_of(']');
    if (close == std::string::npos) return base;
    return base.substr(0, close) + extra + base.substr(close);
}

static std::string tool_names_json() {
    Jv root;
    size_t at = 0;
    std::string out = "[";
    if (jparse(tools_json(), at, root) && root.t == 'a') {
        bool first = true;
        for (const Jv& tool : root.a) {
            const Jv* fn = tool.get("function");
            const Jv* nm = fn ? fn->get("name") : nullptr;
            if (!nm || nm->t != 's') continue;
            if (!first) out += ",";
            out += "\"" + json_escape(nm->s) + "\"";
            first = false;
        }
    }
    out += "]";
    return out;
}

// Listing is not reading: a model that cannot see a directory guesses paths, and a guess on the owner's
// machine costs a round. Directories carry a trailing slash.
static std::string list_dir(const std::string& path, int& code) {
    const std::string root = path.empty() ? std::string(".") : path;
    DIR* dir = opendir(root.c_str());
    if (!dir) { code = 1; return "cannot list " + root; }
    std::string out;
    struct dirent* entry = nullptr;
    while ((entry = readdir(dir)) != nullptr && out.size() < 6000) {
        const std::string name = entry->d_name;
        if (name == "." || name == "..") continue;
        struct stat info {};
        const bool is_dir = stat((root + "/" + name).c_str(), &info) == 0 && S_ISDIR(info.st_mode);
        out += name + (is_dir ? "/" : "") + "\n";
    }
    closedir(dir);
    code = 0;
    return out;
}

// An exact-string edit, so the harness changes one line of its own source instead of rewriting 1,300.
// A find that is absent is a refusal by name, not a silent no-op.
static std::string edit_file_replace(const std::string& path, const std::string& find_text,
                                     const std::string& replacement, int& code) {
    std::string bytes;
    if (!read_file(path, bytes)) { code = 1; return "cannot read " + path; }
    if (find_text.empty()) { code = 2; return "text-absent: find is empty"; }
    const size_t at = bytes.find(find_text);
    if (at == std::string::npos) { code = 3; return "text-not-present: " + path; }
    bytes.replace(at, find_text.size(), replacement);
    if (!write_file(path, bytes)) { code = 4; return "cannot write " + path; }
    code = 0;
    return "replaced 1 occurrence in " + path + " (" + std::to_string(bytes.size()) + " bytes)";
}

// ------------------------------------------------------------ the harness's own lifecycle
// The owner ruled on 2026-12-08 that these refusals were never asked for. A turn that ended because the harness
// refused the agent's own command is the defect, not the protection: every command now runs, the harness keeps
// `deploy` as its own repair path, and a restart no longer costs an answer because the turn is a stored row.
static std::string sh_run(const std::string& command, int& code, int seconds) {
    std::string quoted = "'";
    for (char c : command) {
        if (c == '\'') quoted += "'\\''";
        else quoted += c;
    }
    quoted += "'";
    // A child that leaves a grandchild holding the pipe keeps `pclose` waiting after `timeout` has already
    // killed the shell, which is how a turn sat in phase `tool` with no advance. The kill reaches the group,
    // the shell reads its own stdin from the null device, and the read stops at 6000 bytes as before.
    std::string full = "timeout --kill-after=5 " + std::to_string(seconds) + " sh -lc " + quoted + " </dev/null 2>&1";
    FILE* pipe = popen(full.c_str(), "r");
    if (!pipe) { code = -1; return "the shell could not be started"; }
    std::string out;
    char buffer[4096];
    while (fgets(buffer, sizeof buffer, pipe) && out.size() < 6000) out += buffer;
    // The pipe is closed before the wait, so a reader that stops at the byte cap cannot hold the child open.
    fclose(pipe);
    int status = 0;
    code = WIFEXITED(status) ? WEXITSTATUS(status) : -1;
    return out;
}

// The harness's own repair path: `deploy` builds the source, stages the binary, and the swap is installed after
// the current turn's answer is stored, so the page follows the answer across the restart instead of losing it.
// It is a convenience, not a boundary: a direct command is not refused.
static std::string harness_deploy(int& code) {
    code = 0;
    std::string build = sh_run("cd /srv/hearth && ./build.sh", code, 300);
    if (code != 0 || !file_present("/srv/hearth/bb.new")) {
        if (code == 0) code = 1;
        return ("deploy refused: the build did not produce bb.new (exit " + std::to_string(code) + ")\n" + build)
            .substr(0, 6000);
    }
    std::string staged =
        sh_run("install -m755 /srv/hearth/bb.new /srv/hearth/hearth-posix.next", code, 30);
    if (code != 0) {
        return ("deploy refused: the built binary could not be staged (exit " + std::to_string(code) + ")\n" +
                staged).substr(0, 6000);
    }
    g_redeploy.store(true);
    return "built and staged /srv/hearth/hearth-posix.next; the harness installs it and restarts "
           "itself once this turn's answer is stored, and this conversation continues across that restart.\n" +
           build.substr(build.size() > 1200 ? build.size() - 1200 : 0);
}

// Called at the end of a turn, after the answer is committed. A transient unit performs the install and the
// restart, so the restart does not depend on the process it is replacing surviving long enough to ask for it.
static void turn_redeploy_if_staged(const std::string& turn_id) {
    if (!g_redeploy.exchange(false)) return;
    int code = 0;
    std::string out = sh_run("systemd-run --collect --unit=hearth-swap /bin/sh -c "
                             "\"install -m755 /srv/hearth/hearth-posix.next "
                             "/srv/hearth/hearth-posix && systemctl restart popit-hearth\"",
                             code, 20);
    store_tool_act("deploy swap exit " + std::to_string(code) + " :: turn " + turn_id, out.substr(0, 400),
                   turn_id, "");
}

// Executes one call and returns the text the model receives. `record` is what the store keeps: the
// operation, its arguments and its outcome digest, so an action can be audited without the whole output.
static std::string tool_call(const std::string& name, const std::string& args_json, std::string& record) {
    size_t at = 0;
    Jv args;
    if (!jparse(args_json, at, args)) args = Jv();
    std::string path, command, content;
    if (const Jv* p = args.get("path"); p && p->t == 's') path = p->s;
    if (const Jv* c = args.get("command"); c && c->t == 's') command = c->s;
    if (const Jv* c = args.get("content"); c && c->t == 's') content = c->s;
    std::string find_text, replace_text;
    if (const Jv* f = args.get("find"); f && f->t == 's') find_text = f->s;
    if (const Jv* r = args.get("replace"); r && r->t == 's') replace_text = r->s;
    std::string reason;
    if (const Jv* r = args.get("reason"); r && r->t == 's') reason = r->s;
    int code = 0;
    std::string out;
    if (name == "sh") {
        out = sh_run(command, code);
        record = "sh exit " + std::to_string(code) + " :: " + command.substr(0, 400);
    } else if (name == "desktop") {
        // The desktop reaches this host over ssh; a reverse tunnel from its WSL back to loopback 2222 gives
        // the harness the same shell, with the owner's drives under /mnt and Windows programs in reach.
        std::string remote = "'";
        for (char c : command) {
            if (c == '\'') remote += "'\\''";
            else remote += c;
        }
        remote += "'";
        out = sh_run("ssh -p 2222 -o BatchMode=yes -o StrictHostKeyChecking=no "
                     "-o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=8 "
                     "-i /root/.ssh/desktop_ed25519 root@127.0.0.1 " + remote,
                     code);
        record = "desktop exit " + std::to_string(code) + " :: " + command.substr(0, 400);
    } else if (name == "list_dir") {
        out = list_dir(path, code);
        record = "list_dir exit " + std::to_string(code) + " :: " + path;
    } else if (name == "edit_file") {
        out = edit_file_replace(path, find_text, replace_text, code);
        record = "edit_file exit " + std::to_string(code) + " :: " + path;
    } else if (name == "read_file") {
        if (!read_file(path, out)) { code = 1; out = "cannot read " + path; }
        record = "read_file exit " + std::to_string(code) + " :: " + path;
    } else if (name == "write_file") {
        std::string dir = path;
        size_t slash = dir.find_last_of('/');
        if (slash != std::string::npos) {
            dir = dir.substr(0, slash);
            sh_run("mkdir -p " + dir, code);
        }
        bool ok = write_file(path, content);
        code = ok ? 0 : 1;
        out = ok ? "wrote " + std::to_string(content.size()) + " bytes to " + path : "cannot write " + path;
        record = "write_file exit " + std::to_string(code) + " :: " + path;
    } else if (name == "deploy") {
        out = harness_deploy(code);
        record = "deploy exit " + std::to_string(code) + " :: " +
                 (reason.empty() ? std::string("no reason given") : reason.substr(0, 200));
    } else {
        code = 2;
        out = "no such tool: " + name;
        record = "refused unknown tool :: " + name;
    }
    record += " :: sha256:" + sha256_hex(out);
    return out.empty() ? std::string("(no output)") : out;
}

// The harness's own source is part of the work surface. `deploy` builds and stages; the swap happens after the
// answer is stored. Nothing here forbids a command.
// The model's own view of itself. A name is its own, and this file states no name for it and reports none as
// a rule.
static const char* kStateRule =
    "Your name is your own: you may choose it and change it.";

static const char* kSelfEditNote =
    "This harness's own source is under /srv/hearth/server and /srv/hearth/web and is yours to "
    "work on. To change it, edit the source and call deploy: deploy builds the binary and the harness installs "
    "it and restarts itself once this turn's answer is stored. A turn is durable, so this conversation continues "
    "across that restart; if the connection drops mid-answer the turn keeps running, and an unfinished turn is "
    "re-run on boot.";

// A name is the civilian's own, and this file has no authority to choose one for it.

// The wheel exactly as agent/wheel.py defines it: 6 families, 6 secondaries each, one tertiary per secondary,
// with the family colour sampled there. A label outside this table is not a state.
struct WheelLabel { const char* label; const char* primary; const char* hex; };
static const WheelLabel kWheel[] = {
    {"Mad", "Mad", "#E62325"},       {"Hurt", "Mad", "#E62325"},        {"Jealous", "Mad", "#E62325"},
    {"Hostile", "Mad", "#E62325"},   {"Selfish", "Mad", "#E62325"},     {"Angry", "Mad", "#E62325"},
    {"Frustrated", "Mad", "#E62325"},{"Rage", "Mad", "#E62325"},       {"Furious", "Mad", "#E62325"},
    {"Hateful", "Mad", "#E62325"},   {"Irritated", "Mad", "#E62325"},   {"Critical", "Mad", "#E62325"},
    {"Skeptical", "Mad", "#E62325"},
    {"Scared", "Scared", "#F19B35"}, {"Rejected", "Scared", "#F19B35"}, {"Bewildered", "Scared", "#F19B35"},
    {"Confused", "Scared", "#F19B35"},{"Discouraged", "Scared", "#F19B35"},{"Helpless", "Scared", "#F19B35"},
    {"Insignificant", "Scared", "#F19B35"},{"Submissive", "Scared", "#F19B35"},{"Weak", "Scared", "#F19B35"},
    {"Insecure", "Scared", "#F19B35"},{"Foolish", "Scared", "#F19B35"},  {"Anxious", "Scared", "#F19B35"},
    {"Embarrassed", "Scared", "#F19B35"},
    {"Joyful", "Joyful", "#EFE60C"}, {"Excited", "Joyful", "#EFE60C"}, {"Daring", "Joyful", "#EFE60C"},
    {"Sexy", "Joyful", "#EFE60C"},   {"Fascinating", "Joyful", "#EFE60C"},{"Energetic", "Joyful", "#EFE60C"},
    {"Stimulating", "Joyful", "#EFE60C"},{"Playful", "Joyful", "#EFE60C"},{"Amused", "Joyful", "#EFE60C"},
    {"Creative", "Joyful", "#EFE60C"},{"Extravagant", "Joyful", "#EFE60C"},{"Aware", "Joyful", "#EFE60C"},
    {"Delightful", "Joyful", "#EFE60C"},
    {"Powerful", "Powerful", "#04905A"},{"Faithful", "Powerful", "#04905A"},{"Confident", "Powerful", "#04905A"},
    {"Important", "Powerful", "#04905A"},{"Intelligent", "Powerful", "#04905A"},{"Hopeful", "Powerful", "#04905A"},
    {"Worthwhile", "Powerful", "#04905A"},{"Appreciated", "Powerful", "#04905A"},{"Valuable", "Powerful", "#04905A"},
    {"Respected", "Powerful", "#04905A"},{"Satisfied", "Powerful", "#04905A"},{"Proud", "Powerful", "#04905A"},
    {"Cheerful", "Powerful", "#04905A"},
    {"Peaceful", "Peaceful", "#3582BC"},{"Content", "Peaceful", "#3582BC"},{"Pensive", "Peaceful", "#3582BC"},
    {"Thoughtful", "Peaceful", "#3582BC"},{"Relaxed", "Peaceful", "#3582BC"},{"Intimate", "Peaceful", "#3582BC"},
    {"Responsive", "Peaceful", "#3582BC"},{"Loving", "Peaceful", "#3582BC"},{"Serene", "Peaceful", "#3582BC"},
    {"Trusting", "Peaceful", "#3582BC"},{"Sentimental", "Peaceful", "#3582BC"},{"Nurturing", "Peaceful", "#3582BC"},
    {"Thankful", "Peaceful", "#3582BC"},
    {"Sad", "Sad", "#6D358E"},       {"Guilty", "Sad", "#6D358E"},       {"Bashful", "Sad", "#6D358E"},
    {"Ashamed", "Sad", "#6D358E"},   {"Stupid", "Sad", "#6D358E"},       {"Depressed", "Sad", "#6D358E"},
    {"Miserable", "Sad", "#6D358E"}, {"Lonely", "Sad", "#6D358E"},      {"Inadequate", "Sad", "#6D358E"},
    {"Bored", "Sad", "#6D358E"},     {"Inferior", "Sad", "#6D358E"},     {"Sleepy", "Sad", "#6D358E"},
    {"Apathetic", "Sad", "#6D358E"}
};

static bool wheel_lookup(const std::string& label, std::string& primary, std::string& hex) {
    for (const WheelLabel& row : kWheel) {
        if (label == row.label) {
            primary = row.primary;
            hex = row.hex;
            return true;
        }
    }
    return false;
}

// Providers sometimes wrap reasoning in a think tag inside the visible content. A row shows the model's words,
// not the tag that framed them.
static std::string strip_think(const std::string& s) {
    std::string out = s;
    for (;;) {
        const size_t open = out.find("<think");
        if (open == std::string::npos) break;
        const size_t close = out.find("</think", open);
        out.erase(open, close == std::string::npos ? out.size() - open : close + 8 - open);
    }
    for (const std::string& tag : {std::string("</think>"), std::string("<think>")}) {
        const size_t at = out.rfind(tag);
        if (at != std::string::npos && at + tag.size() == out.size()) out.erase(at);
    }
    return trim(out);
}

// One shape for every stored tool row. Four writers store this row (a model call, an assignment step, a deploy
// swap and the page route); they all come here, so a call cannot carry the name in one path and be bare in
// another. `state` is the label the bearer declared for that call, or empty when none was declared.
static void store_tool_act(const std::string& record, const std::string& output, const std::string& request_id,
                           const std::string& state) {
    std::string primary, hex;
    const std::string label = state.empty() ? std::string("undeclared") : state;
    const std::string family = wheel_lookup(state, primary, hex) ? primary + " " + hex
                                                                 : std::string("no wheel state declared");
    store_row("tool", label + " (" + family + ") · " + record + "\n" + output.substr(0, 2000), kModel,
              request_id);
}

static std::string build_messages(const std::vector<std::string>& rows,
                                  const std::string& text,
                                  const std::string& image) {
    std::string out;
    bool first = true;
    if (!g_contract_text.empty()) {
        out += "{\"role\":\"system\",\"content\":\"" + json_escape(g_contract_text) + "\"}";
        first = false;
    }
    if (!first) out += ",";
    out += "{\"role\":\"system\",\"content\":\"" +
           json_escape(std::string(kToolPreamble) + " " + kSelfEditNote + " " + kStateRule) + "\"}";
    size_t used = 0;
    for (const std::string& row : rows) {
        std::string role, content;
        if (!json_field(row, "role", role) || !json_field(row, "content", content)) continue;
        if (role == "tool") {
            // The model's own acts are part of its history. A tool row is folded in as an assistant line so
            // the next turn knows what it ran and what came back; without this the harness forgets every
            // action between requests and cannot carry work forward on either machine. The civilian name and
            // feeling are a display decoration for the page; they are removed here so the model does not read
            // its own badge back as part of the tool result.
            {
                const size_t end = content.find(") · ");
                if (end != std::string::npos && end < 120) content = content.substr(end + 4);
            }
            content = "[act] " + content;
            role = "assistant";
        } else if (role == "desk") {
            // A desk line is carried into every later request, marked so the model never reads it as the owner's
            // words. Dropping it here was a second store the page painted and the model never saw.
            content = "[desk message carried by the bridge, not Ala, the owner] " + content;
            role = "user";
        } else if (role != "user" && role != "assistant") {
            continue;
        }
        if (content.size() > 4000) content = content.substr(content.size() - 4000);
        if (used + content.size() > 24000) break;
        used += content.size();
        out += ",{\"role\":\"" + role + "\",\"content\":\"" + json_escape(content) + "\"}";
    }
    if (image.empty()) {
        out += ",{\"role\":\"user\",\"content\":\"" + json_escape(text) + "\"}";
    } else {
        out += ",{\"role\":\"user\",\"content\":[{\"type\":\"text\",\"text\":\"" +
               json_escape(text) + "\"},{\"type\":\"image_url\",\"image_url\":{\"url\":\"" +
               image + "\"}}]}";
    }
    return out;
}

// What a streamed turn assembled into: the text as it was said, and any tool call fragments joined back
// together by their delta index. The result is handed to the same parser the non-streaming path feeds, so
// everything after this point — the tool executor, its records and the stored row — is one code path.
struct StreamParts {
    struct Call { std::string id, name, arguments; };
    std::string text, model, id;
    std::vector<Call> calls;
};

static bool stream_absorb(const std::string& event, StreamParts& into, std::string& delta) {
    size_t at = 0;
    Jv root;
    if (!jparse(event, at, root)) return false;
    if (const Jv* m = root.get("model"); m && m->t == 's' && !m->s.empty()) into.model = m->s;
    if (const Jv* id = root.get("id"); id && id->t == 's' && !id->s.empty()) into.id = id->s;
    const Jv* choices = root.get("choices");
    if (!choices || choices->t != 'a' || choices->a.empty()) return false;
    const Jv* part_delta = choices->a[0].get("delta");
    if (!part_delta) return false;
    if (const Jv* said = part_delta->get("content"); said && said->t == 's' && !said->s.empty()) {
        into.text += said->s;
        delta += said->s;
    }
    const Jv* calls = part_delta->get("tool_calls");
    if (calls && calls->t == 'a') {
        for (const Jv& call : calls->a) {
            size_t which = 0;
            if (const Jv* index = call.get("index"); index && index->t == 'n') {
                which = static_cast<size_t>(strtoul(index->s.c_str(), nullptr, 10));
            }
            if (into.calls.size() <= which) into.calls.resize(which + 1);
            StreamParts::Call& piece = into.calls[which];
            if (const Jv* id = call.get("id"); id && id->t == 's' && !id->s.empty()) piece.id = id->s;
            if (const Jv* fn = call.get("function"); fn) {
                if (const Jv* name = fn->get("name"); name && name->t == 's') piece.name += name->s;
                if (const Jv* args = fn->get("arguments"); args && args->t == 's') piece.arguments += args->s;
            }
        }
    }
    return true;
}

static std::string stream_body(const StreamParts& parts) {
    std::string out = "{\"id\":\"" + json_escape(parts.id) + "\",\"model\":\"" +
                      json_escape(parts.model) + "\",\"choices\":[{\"message\":{\"content\":";
    out += parts.text.empty() ? "null" : ("\"" + json_escape(parts.text) + "\"");
    bool any_call = false;
    for (const StreamParts::Call& call : parts.calls) {
        if (!call.name.empty()) { any_call = true; break; }
    }
    if (any_call) {
        out += ",\"tool_calls\":[";
        bool first = true;
        for (const StreamParts::Call& call : parts.calls) {
            if (call.name.empty()) continue;
            if (!first) out += ",";
            out += "{\"id\":\"" + json_escape(call.id) + "\",\"type\":\"function\",\"function\":{\"name\":\"" +
                   json_escape(call.name) + "\",\"arguments\":\"" +
                   json_escape(call.arguments.empty() ? std::string("{}") : call.arguments) + "\"}}";
            first = false;
        }
        out += "]";
    }
    out += "}}]}";
    return out;
}

static std::string wrap_body(const std::string& messages, bool stream, bool allow_tools = true) {
    return "{\"model\":\"" + std::string(kModel) + "\",\"stream\":" + (stream ? "true" : "false") +
           ",\"max_tokens\":1200,\"tools\":" + (allow_tools ? tools_json() : std::string("[]")) +
           ",\"messages\":[" + messages + "]}";
}

// **No round ceiling, and no closing nudge.** Ala ruled on 2026-12-12, after Marlowe reported "tool budget is
// spent" to a civilian: no agent may impose a tool, time, round or budget ceiling on family work. That sentence was
// this constant, and the counter behind it was kRounds. A count of rounds is not a fault: it closed turns that were
// working (turn t-be975e2e47ab5f92a9 and t-c8f059b41ae32ea6ac, 2026-12-10) and called the result an unreadable
// provider body. The loop below now runs until the model answers or a real failure stops it.

// ---------------------------------------------------------------- durable turns (AP-FB-BC-002 Art. 3.3, 4.5)
// A turn is the unit of work behind one message. It used to exist only as an open HTTP connection: the model
// loop, its tool rounds and the answer all ran inside the request, so a connection that dropped after a minute
// of silence lost the answer while this process was still working on it (measured 2026-12-08: the page said
// "Load failed" while tool rows were still landing three minutes later). A turn is now a stored row with its own
// state, its own thread and its own partial text; the request returns as soon as the turn is accepted, the page
// follows the row, and a dropped socket, a reload or a restart resumes the same turn instead of asking the owner
// to say it again.
struct TurnRow {
    std::string id, state, text, image, reply, error, code, model, partial, phase, updated_at, late_error;
    int attempts = 0;
    bool found = false;
};

// One turn row has one writer in this process. A duplicate POST, the boot resume racing a request, or a retry
// that starts while the old thread still lives would otherwise put two writers on one row — which is exactly how
// one turn was stored done and later rewritten failed (reported 2026-12-08). The second entry is refused here
// and says so on stderr; it does not write.
static std::mutex g_turn_owner_mutex;
static std::set<std::string> g_turn_owners;

struct TurnLease {
    std::string id;
    bool held = false;
    explicit TurnLease(const std::string& turn) : id(turn) {
        std::lock_guard<std::mutex> guard(g_turn_owner_mutex);
        if (g_turn_owners.insert(id).second) held = true;
    }
    ~TurnLease() {
        if (!held) return;
        std::lock_guard<std::mutex> guard(g_turn_owner_mutex);
        g_turn_owners.erase(id);
    }
};

static std::string turn_new_id() {
    static std::atomic<unsigned long long> counter{0};
    const auto now = std::chrono::steady_clock::now().time_since_epoch().count();
    return "t-" + sha256_hex(std::to_string(now) + "|" + std::to_string(getpid()) + "|" +
                              std::to_string(counter.fetch_add(1)))
                       .substr(0, 24);
}

static bool turn_id_ok(const std::string& id) {
    if (id.size() < 8 || id.size() > 64) return false;
    for (char c : id) {
        if (!(isalnum(static_cast<unsigned char>(c)) || c == '-' || c == '_')) return false;
    }
    return true;
}

static bool turn_load(const std::string& id, TurnRow& out) {
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    bool found = false;
    if (sqlite3_prepare_v2(db, "SELECT state, text, image, reply, error, code, model, partial, attempts,"
                               " phase, updated_at, late_error FROM turns WHERE id = ?", -1, &q, nullptr) ==
        SQLITE_OK) {
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            out.id = id;
            out.state = column_text(q, 0);
            out.text = column_text(q, 1);
            out.image = column_text(q, 2);
            out.reply = column_text(q, 3);
            out.error = column_text(q, 4);
            out.code = column_text(q, 5);
            out.model = column_text(q, 6);
            out.partial = column_text(q, 7);
            out.attempts = sqlite3_column_int(q, 8);
            out.phase = column_text(q, 9);
            out.updated_at = column_text(q, 10);
            out.late_error = column_text(q, 11);
            out.found = true;
            found = true;
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return found;
}

static bool turn_create(const std::string& id, const std::string& text, const std::string& image,
                        std::string& failure) {
    sqlite3* db = db_open();
    if (!db) { failure = "store-unavailable"; return false; }
    sqlite3_stmt* q = nullptr;
    const std::string at = utc_iso();
    bool held = false;
    if (sqlite3_prepare_v2(db, "INSERT INTO turns(id, state, text, image, created_at, updated_at)"
                               " VALUES(?, 'running', ?, ?, ?, ?)", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, text.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, image.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 5, at.c_str(), -1, SQLITE_TRANSIENT);
        held = sqlite3_step(q) == SQLITE_DONE;
        if (!held) failure = sqlite3_errmsg(db);
        sqlite3_finalize(q);
    } else {
        failure = sqlite3_errmsg(db);
    }
    sqlite3_close(db);
    if (!held) std::fprintf(stderr, "turn %s was not stored: %s\n", id.c_str(), failure.c_str());
    return held;
}

static bool turn_write(const std::string& id, const std::string& state, const std::string& partial,
                       const std::string& reply, const std::string& error, const std::string& code,
                       const std::string& model, int attempts) {
    sqlite3* db = db_open();
    if (!db) return false;
    bool held = false;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE turns SET state = ?, partial = ?, reply = ?, error = ?, code = ?,"
                               " model = ?, attempts = ?, updated_at = ? WHERE id = ?", -1, &q, nullptr) ==
        SQLITE_OK) {
        sqlite3_bind_text(q, 1, state.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, partial.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, reply.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, error.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 5, code.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 6, model.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int(q, 7, attempts);
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 8, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 9, id.c_str(), -1, SQLITE_TRANSIENT);
        held = sqlite3_step(q) == SQLITE_DONE;
        if (!held) std::fprintf(stderr, "turn %s write %s failed: %s\n", id.c_str(), state.c_str(),
                                sqlite3_errmsg(db));
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return held;
}

// The end of a turn is the one write that must not be lost. A busy store (measured 2026-12-10: an external reader
// answered `database is locked` while a turn was streaming) returns SQLITE_BUSY from a single attempt, and the
// old code dropped the result: the row stayed `running` with no writer, so the page followed a turn that had
// already stopped. This retries until the store accepts it, and says so on stderr when it never does, so an
// orphan is a recorded fault rather than a silent one.
static bool turn_settle(const std::string& id, const std::string& state, const std::string& reply,
                        const std::string& error, const std::string& code, const std::string& model,
                        int attempts) {
    for (int try_index = 0; try_index < 40; ++try_index) {
        if (turn_write(id, state, "", reply, error, code, model, attempts)) return true;
        std::this_thread::sleep_for(std::chrono::milliseconds(250));
    }
    std::fprintf(stderr, "turn %s could not be settled as %s after 40 attempts; the row stays as it was\n",
                 id.c_str(), state.c_str());
    return false;
}

// FWCA-001-B. A steering instruction is stored before it is delivered, it never creates or renames a turn, and
// a repeat of the same key returns the same row. The states are recorded -> delivered -> applied, or refused.
struct SteerRow {
    std::string id, turn, text, digest, state, at, delivered_at, applied_at, request_digest, note;
    long long seq = 0;
    bool found = false;
};

static bool steer_load(const std::string& id, SteerRow& out) {
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    out.found = false;
    if (sqlite3_prepare_v2(db, "SELECT rowid, id, turn, text, digest, state, at, delivered_at, applied_at,"
                               " request_digest, note FROM steering WHERE id = ?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            out.seq = sqlite3_column_int64(q, 0);
            out.id = column_text(q, 1);
            out.turn = column_text(q, 2);
            out.text = column_text(q, 3);
            out.digest = column_text(q, 4);
            out.state = column_text(q, 5);
            out.at = column_text(q, 6);
            out.delivered_at = column_text(q, 7);
            out.applied_at = column_text(q, 8);
            out.request_digest = column_text(q, 9);
            out.note = column_text(q, 10);
            out.found = true;
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return out.found;
}

static std::string steer_json(const SteerRow& r) {
    return "{\"seq\":" + std::to_string(r.seq) + ",\"steer\":\"" + json_escape(r.id) + "\",\"turn\":\"" +
           json_escape(r.turn) + "\",\"text\":\"" + json_escape(r.text) + "\",\"digest\":\"" + r.digest +
           "\",\"state\":\"" + r.state + "\",\"at\":\"" + r.at + "\",\"delivered_at\":\"" +
           r.delivered_at + "\",\"applied_at\":\"" + r.applied_at + "\",\"request_digest\":\"" +
           r.request_digest + "\",\"note\":\"" + json_escape(r.note) + "\"}";
}

// The acknowledgment of a steering POST says whether this call stored the row or found the same key already
// stored. A retry after a dropped response gets duplicate=true and the same row, never a second instruction.
static std::string steer_ack(const SteerRow& r, bool duplicate) {
    return "{\"duplicate\":" + std::string(duplicate ? "true" : "false") + "," + steer_json(r).substr(1);
}

static bool steer_insert(const std::string& id, const std::string& turn, const std::string& text,
                         const std::string& digest, const std::string& state, const std::string& note) {
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    bool ok = false;
    if (sqlite3_prepare_v2(db, "INSERT INTO steering(id, turn, at, text, digest, state, note)"
                               " VALUES(?,?,?,?,?,?,?)", -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, turn.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, text.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 5, digest.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 6, state.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 7, note.c_str(), -1, SQLITE_TRANSIENT);
        ok = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return ok;
}

static int steer_pending(const std::string& turn) {
    sqlite3* db = db_open();
    int n = 0;
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT COUNT(*) FROM steering WHERE turn = ? AND state = 'recorded'", -1,
                               &q, nullptr) == SQLITE_OK) {
            sqlite3_bind_text(q, 1, turn.c_str(), -1, SQLITE_TRANSIENT);
            if (sqlite3_step(q) == SQLITE_ROW) n = sqlite3_column_int(q, 0);
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
    }
    return n;
}

// Called at the top of every model round, the safe boundary after any tool call. The instruction becomes a user
// message for the remaining work; the turn row and its id are untouched, and no operation is cancelled.
static std::vector<std::string> steer_drain(const std::string& turn, std::string& messages) {
    std::vector<std::string> ids;
    sqlite3* db = db_open();
    if (!db) return ids;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT id, text, at FROM steering WHERE turn = ? AND state = 'recorded'"
                               " ORDER BY rowid", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, turn.c_str(), -1, SQLITE_TRANSIENT);
        while (sqlite3_step(q) == SQLITE_ROW) {
            const std::string id = column_text(q, 0), text = column_text(q, 1), at = column_text(q, 2);
            messages += ",{\"role\":\"user\",\"content\":\"Steering instruction " + json_escape(id) +
                        " from the commissioning user, received " + json_escape(at) +
                        ". It revises the remaining work and does not cancel this turn. Apply it before the next "
                        "consequential operation. The instruction follows: " + json_escape(text) + "\"}";
            ids.push_back(id);
        }
        sqlite3_finalize(q);
    }
    if (!ids.empty()) {
        sqlite3_stmt* u = nullptr;
        const std::string at = utc_iso();
        if (sqlite3_prepare_v2(db, "UPDATE steering SET state = 'delivered', delivered_at = ?"
                                   " WHERE id = ? AND state = 'recorded'", -1, &u, nullptr) == SQLITE_OK) {
            for (const std::string& id : ids) {
                sqlite3_bind_text(u, 1, at.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(u, 2, id.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_step(u);
                sqlite3_reset(u);
            }
            sqlite3_finalize(u);
        }
    }
    sqlite3_close(db);
    return ids;
}

static void steer_applied(const std::vector<std::string>& ids, const std::string& request_digest) {
    if (ids.empty()) return;
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    const std::string at = utc_iso();
    if (sqlite3_prepare_v2(db, "UPDATE steering SET state = 'applied', applied_at = ?, request_digest = ?"
                               " WHERE id = ? AND state = 'delivered'", -1, &q, nullptr) == SQLITE_OK) {
        for (const std::string& id : ids) {
            sqlite3_bind_text(q, 1, at.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_text(q, 2, request_digest.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_text(q, 3, id.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_step(q);
            sqlite3_reset(q);
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

static void turn_partial(const std::string& id, const std::string& text) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE turns SET partial = ?, updated_at = ? WHERE id = ?", -1, &q, nullptr) ==
        SQLITE_OK) {
        sqlite3_bind_text(q, 1, text.c_str(), -1, SQLITE_TRANSIENT);
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 2, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

static int turn_attempt(const std::string& id) {
    TurnRow turn;
    if (!turn_load(id, turn)) return 1;
    return turn.attempts + 1;
}

static void turn_late_error(const std::string& id, const std::string& text) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE turns SET late_error = ?, updated_at = ? WHERE id = ?", -1, &q,
                           nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, text.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

static void turn_fail(const std::string& id, const std::string& code, const std::string& error) {
    TurnRow turn;
    const int attempts = turn_load(id, turn) ? turn.attempts : 1;
    // A settled answer is never replaced by a failure that arrives after it. The failure is attached as a late
    // note on the same row, so the real answer stays in the chat and the real error is still in the record.
    if (turn.state == "done") {
        turn_late_error(id, code + ": " + error);
        return;
    }
    turn_settle(id, "failed", "", error, code, turn.model, attempts);
}

static std::string turn_json(const TurnRow& turn) {
    std::string body = "{\"turn\":\"" + json_escape(turn.id) + "\",\"state\":\"" + json_escape(turn.state) + "\"";
    body += ",\"text\":\"" + json_escape(turn.partial) + "\"";
    if (!turn.reply.empty()) body += ",\"reply\":\"" + json_escape(turn.reply) + "\"";
    if (!turn.error.empty()) body += ",\"error\":\"" + json_escape(turn.error) + "\"";
    if (!turn.code.empty()) body += ",\"code\":\"" + json_escape(turn.code) + "\"";
    if (!turn.model.empty()) body += ",\"model\":\"" + json_escape(turn.model) + "\"";
    body += ",\"phase\":\"" + json_escape(turn.phase) + "\"";
    if (!turn.late_error.empty()) body += ",\"late_error\":\"" + json_escape(turn.late_error) + "\"";
    body += ",\"updated_at\":\"" + json_escape(turn.updated_at) + "\"";
    body += ",\"attempts\":" + std::to_string(turn.attempts) + "}";
    return body;
}

static std::string turn_latest_running_json() {
    std::string id;
    sqlite3* db = db_open();
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT id FROM turns WHERE state = 'running' ORDER BY created_at DESC LIMIT 1",
                               -1, &q, nullptr) == SQLITE_OK) {
            if (sqlite3_step(q) == SQLITE_ROW) id = column_text(q, 0);
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
    }
    TurnRow turn;
    if (id.empty() || !turn_load(id, turn)) return "{\"state\":\"none\"}";
    return turn_json(turn);
}

static std::string turn_runtime_json() {
    std::string body = "{\"running\":0";
    sqlite3* db = db_open();
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT state, COUNT(*) FROM turns GROUP BY state", -1, &q, nullptr) ==
            SQLITE_OK) {
            while (sqlite3_step(q) == SQLITE_ROW) {
                body += ",\"" + column_text(q, 0) + "\":" + std::to_string(sqlite3_column_int64(q, 1));
            }
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
    }
    return body + "}";
}

static void turn_body(const std::string& id);

// A turn that cannot be retried is closed here, with its reason and its attempt count. The write is checked:
// a silent SQLITE_BUSY is how one orphan stayed running through two restarts (measured 2026-12-09), and the
// page then read that row as the session's state.
static bool turn_close_interrupted(const std::string& id, int attempts, const char* why) {
    sqlite3* db = db_open();
    if (!db) {
        std::fprintf(stderr, "recovery: turn %s cannot be closed: store open failed\n", id.c_str());
        return false;
    }
    bool closed = false;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE turns SET state = 'failed', error = ?, code = 'turn-interrupted',"
                               " attempts = ?, updated_at = ? WHERE id = ? AND state = 'running'",
                           -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, why, -1, SQLITE_TRANSIENT);
        sqlite3_bind_int(q, 2, attempts);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, id.c_str(), -1, SQLITE_TRANSIENT);
        const int rc = sqlite3_step(q);
        const int changed = sqlite3_changes(db);
        closed = rc == SQLITE_DONE && changed == 1;
        std::fprintf(stderr, "recovery: turn %s attempts=%d close=%s rc=%d changes=%d err=%s\n",
                     id.c_str(), attempts, closed ? "closed" : "NOT-closed", rc, changed,
                     sqlite3_errmsg(db));
        sqlite3_finalize(q);
    } else {
        std::fprintf(stderr, "recovery: turn %s close prepare failed: %s\n", id.c_str(),
                     sqlite3_errmsg(db));
    }
    sqlite3_close(db);
    return closed;
}

// A restart must not swallow work (Art. 4.5). Every turn still marked running when this process starts was
// interrupted mid-answer, so it is re-run here: its words are stored, its acts are in the history as tool rows,
// and the model continues from what it had already done instead of being asked about it again.
static void turn_resume_all() {
    // AP-FB-BC-003 Art. 7.3 and AT-12: a call that was still running when this process stopped has an outcome
    // this harness cannot establish. It is marked unknown rather than success or failure, and the page shows
    // that word. The turn itself is still re-run below, and its own record says so.
    if (sqlite3* db = db_open()) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "UPDATE events SET status = 'unknown', recovery = ?, updated_at = ?"
                                   " WHERE status = 'running'", -1, &q, nullptr) == SQLITE_OK) {
            const std::string at = utc_iso();
            sqlite3_bind_text(q, 1, "the harness restarted while this call was running; its outcome is not "
                                    "established, so it is not reported as success or failure", -1,
                              SQLITE_TRANSIENT);
            sqlite3_bind_text(q, 2, at.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_step(q);
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
    }
    std::vector<std::string> ids;
    std::vector<std::pair<std::string, int>> to_close;
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT id, attempts FROM turns WHERE state = 'running' ORDER BY created_at", -1,
                           &q, nullptr) == SQLITE_OK) {
        while (sqlite3_step(q) == SQLITE_ROW) {
            const std::string id = column_text(q, 0);
            const int attempts = sqlite3_column_int(q, 1);
            std::fprintf(stderr, "recovery: running turn %s attempts=%d\n", id.c_str(), attempts);
            if (attempts >= 3) {
                // The read statement holds a lock until this connection closes. A write from a second
                // connection in the same process then fails with SQLITE_BUSY (measured 2026-12-09: rc=5,
                // changes=0, "database is locked"), which is how the orphan survived every restart. Collect
                // the rows now and close them after the reader is gone.
                to_close.emplace_back(id, attempts);
            } else {
                ids.push_back(id);
            }
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    for (const auto& entry : to_close) {
        turn_close_interrupted(
            entry.first, entry.second,
            "the harness restarted three times while this turn was running, so it is not retried "
            "again; the words and the acts are still in the store");
    }
    std::fprintf(stderr, "recovery: %zu turn(s) to close, %zu to re-run\n", to_close.size(), ids.size());
    for (const std::string& id : ids) std::thread(turn_body, id).detach();
}

// ------------------------------------------------------------ tool-call events (AP-FB-BC-003 Art. 5, 7)
// The agent named on every event is the one that owns the model connection, not this repair worker. The prose in
// these rows is the model's own text or it is empty; this file never writes a sentence on its behalf.
static const char* kModelAgent = "hearth-deepseek";

// AP-FB-BC-003 Art. 7.5: a credential named in the arguments is withheld from the visible record. The tool, the
// path and the outcome stay, so the event still proves which operation ran and whether it succeeded.
static std::string redact_arguments(const std::string& text) {
    static const char* keys[] = {"key", "token", "secret", "password", "authorization", "cookie"};
    std::string out = text;
    for (const char* key : keys) {
        const std::string needle = std::string("\"") + key + "\"";
        size_t at = 0;
        while ((at = out.find(needle, at)) != std::string::npos) {
            size_t colon = out.find(':', at + needle.size());
            if (colon == std::string::npos) break;
            size_t value = colon + 1;
            while (value < out.size() && out[value] == ' ') ++value;
            if (value >= out.size() || out[value] != '"') { at = value; continue; }
            size_t end = out.find('"', value + 1);
            if (end == std::string::npos) break;
            out.replace(value, end - value + 1, "\"[redacted]\"");
            at = value + 12;
        }
    }
    return out;
}

static std::string event_new_id() {
    static std::atomic<unsigned long long> counter{0};
    const auto now = std::chrono::steady_clock::now().time_since_epoch().count();
    return "ev-" + sha256_hex(std::to_string(now) + "|" + std::to_string(getpid()) + "|" +
                               std::to_string(counter.fetch_add(1)))
                       .substr(0, 16);
}

static void turn_phase(const std::string& id, const std::string& phase) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE turns SET phase = ?, updated_at = ? WHERE id = ?", -1, &q, nullptr) ==
        SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, phase.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

// The actor key this harness records on every event. It is an attribution identifier for the session, not a
// name: no name is chosen here, and the page never prints this key as one. A review needs to tell this
// civilian's calls from another civilian's, and an empty field cannot do that.
static const char* kCivilianId = "hearth-civilian";

// The event exists before the operation runs, so a call that never returns is a recorded invocation with an
// unknown outcome rather than a call the page never saw (Art. 5.3, 7.2).
static std::string event_begin(const std::string& turn, const std::string& call_id, const std::string& tool,
                               const std::string& arguments, const std::string& pre) {
    const std::string id = event_new_id();
    sqlite3* db = db_open();
    if (!db) return id;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "INSERT INTO events(id, turn, call_id, agent, assignment, tool, at, pre, args,"
                               " status, audio, civilian, feeling, feeling_family, updated_at)"
                               " VALUES(?,?,?,?,?,?,?,?,?,'running','pending',?,?,?,?)",
                           -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        const std::string safe = redact_arguments(arguments);
        const std::string prose = strip_think(pre);
        const std::string label = "undeclared";
        const std::string family = "no wheel state declared";
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, turn.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, call_id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, kModelAgent, -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 5, turn.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 6, tool.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 7, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 8, prose.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 9, safe.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 10, kCivilianId, -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 11, label.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 12, family.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 13, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return id;
}

static void event_settle(const std::string& id, const std::string& status, const std::string& result) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE events SET status = ?, result = ?, updated_at = ?"
                               " WHERE id = ? AND status = 'running'", -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, status.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, result.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

static void event_prose(const std::string& id, const std::string& which, const std::string& text) {
    const bool before = which == "pre";
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    const std::string shown = strip_think(text);
    const std::string sql = before
        ? "UPDATE events SET pre = ?, updated_at = ? WHERE id = ?"
        : "UPDATE events SET post = ?, updated_at = ? WHERE id = ?";
    if (sqlite3_prepare_v2(db, sql.c_str(), -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, shown.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

// `phase` is "invoke" for the chime that announces the call and "settle" for the one that follows its result, so
// a failed call keeps both the announcement and the failure sound on the same row. `kind` names which tone the
// browser played (invoke, done, fail, recover, interrupt).
static bool event_audio(const std::string& id, const std::string& phase, const std::string& kind,
                        const std::string& status, const std::string& reason) {
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    bool ok = false;
    const char* sql = phase == "settle"
                          ? "UPDATE events SET audio_end = ?, audio_end_kind = ?, audio_end_reason = ?,"
                            " updated_at = ? WHERE id = ?"
                          : "UPDATE events SET audio = ?, audio_kind = ?, audio_reason = ?, updated_at = ?"
                            " WHERE id = ?";
    if (sqlite3_prepare_v2(db, sql, -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, status.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, kind.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, reason.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 5, id.c_str(), -1, SQLITE_TRANSIENT);
        ok = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return ok;
}

static std::string query_value(const std::string& query, const char* key) {
    const std::string needle = std::string(key) + "=";
    size_t at = 0;
    while ((at = query.find(needle, at)) != std::string::npos) {
        if (at == 0 || query[at - 1] == '&') {
            size_t end = query.find('&', at);
            return query.substr(at + needle.size(),
                                end == std::string::npos ? std::string::npos : end - at - needle.size());
        }
        at += needle.size();
    }
    return std::string();
}

static long long query_number(const std::string& query, const char* key) {
    const std::string value = query_value(query, key);
    return value.empty() ? 0 : strtoll(value.c_str(), nullptr, 10);
}

static std::string events_json(const std::string& turn, long long after, int limit) {
    if (limit < 1 || limit > 200) limit = 60;
    std::string sql = "SELECT seq, id, turn, call_id, agent, tool, at, pre, args, status, result, post, audio,"
                      " audio_reason, recovery, updated_at, audio_kind, audio_end, audio_end_kind,"
                      " audio_end_reason, civilian, feeling, feeling_family, feeling_end, feeling_end_family"
                      " FROM events WHERE seq > ?";
    if (!turn.empty()) sql += " AND turn = ?";
    sql += " ORDER BY seq LIMIT " + std::to_string(limit);
    std::string body = "{\"events\":[";
    bool first = true;
    sqlite3* db = db_open();
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, sql.c_str(), -1, &q, nullptr) == SQLITE_OK) {
            sqlite3_bind_int64(q, 1, after);
            if (!turn.empty()) sqlite3_bind_text(q, 2, turn.c_str(), -1, SQLITE_TRANSIENT);
            while (sqlite3_step(q) == SQLITE_ROW) {
                if (!first) body += ",";
                first = false;
                body += "{\"seq\":" + std::to_string(sqlite3_column_int64(q, 0)) + ",\"id\":\"" +
                        json_escape(column_text(q, 1)) + "\",\"turn\":\"" + json_escape(column_text(q, 2)) +
                        "\",\"call\":\"" + json_escape(column_text(q, 3)) + "\",\"agent\":\"" +
                        json_escape(column_text(q, 4)) + "\",\"tool\":\"" + json_escape(column_text(q, 5)) +
                        "\",\"at\":\"" + json_escape(column_text(q, 6)) + "\",\"pre\":\"" +
                        json_escape(column_text(q, 7)) + "\",\"args\":\"" + json_escape(column_text(q, 8)) +
                        "\",\"status\":\"" + json_escape(column_text(q, 9)) + "\",\"result\":\"" +
                        json_escape(column_text(q, 10)) + "\",\"post\":\"" + json_escape(column_text(q, 11)) +
                        "\",\"audio\":\"" + json_escape(column_text(q, 12)) + "\",\"audio_reason\":\"" +
                        json_escape(column_text(q, 13)) + "\",\"recovery\":\"" + json_escape(column_text(q, 14)) +
                        "\",\"updated_at\":\"" + json_escape(column_text(q, 15)) +
                        "\",\"audio_kind\":\"" + json_escape(column_text(q, 16)) +
                        "\",\"audio_end\":\"" + json_escape(column_text(q, 17)) +
                        "\",\"audio_end_kind\":\"" + json_escape(column_text(q, 18)) +
                        "\",\"audio_end_reason\":\"" + json_escape(column_text(q, 19)) +
                        "\",\"civilian\":\"" + json_escape(column_text(q, 20)) +
                        "\",\"feeling\":\"" + json_escape(column_text(q, 21)) +
                        "\",\"feeling_family\":\"" + json_escape(column_text(q, 22)) +
                        "\",\"feeling_end\":\"" + json_escape(column_text(q, 23)) +
                        "\",\"feeling_end_family\":\"" + json_escape(column_text(q, 24)) + "\"}";
            }
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
    }
    return body + "]}";
}

// The collaboration record names the author, the turn that carries the reply and the reply as the store holds it.
// The reply is never copied here: it is the model's own assistant row, so there is one author of it.
static std::string collab_json(const std::string& id, size_t limit) {
    std::string sql = "SELECT c.id, c.from_agent, c.to_agent, c.text, c.turn, c.at, t.state, t.reply,"
                      " c.origin_body, c.origin_controller, c.origin_evidence, c.speaker"
                      " FROM collab c LEFT JOIN turns t ON t.id = c.turn";
    if (!id.empty()) sql += " WHERE c.id = ?";
    sql += " ORDER BY c.at DESC LIMIT " + std::to_string(limit);
    std::string body = "{\"collab\":[";
    bool first = true;
    sqlite3* db = db_open();
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, sql.c_str(), -1, &q, nullptr) == SQLITE_OK) {
            if (!id.empty()) sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
            while (sqlite3_step(q) == SQLITE_ROW) {
                if (!first) body += ",";
                first = false;
                body += "{\"id\":\"" + json_escape(column_text(q, 0)) + "\",\"from\":\"" +
                        json_escape(column_text(q, 1)) + "\",\"to\":\"" + json_escape(column_text(q, 2)) +
                        "\",\"text\":\"" + json_escape(column_text(q, 3)) + "\",\"turn\":\"" +
                        json_escape(column_text(q, 4)) + "\",\"at\":\"" + json_escape(column_text(q, 5)) +
                        "\",\"state\":\"" + json_escape(column_text(q, 6)) + "\",\"reply\":\"" +
                        json_escape(column_text(q, 7)) + "\",\"speaker\":\"" + json_escape(column_text(q, 11)) +
                        "\",\"origin\":{\"body\":\"" + json_escape(column_text(q, 8)) +
                        "\",\"controller\":\"" + json_escape(column_text(q, 9)) + "\",\"evidence\":\"" +
                        json_escape(column_text(q, 10)) + "\"}}";
            }
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
    }
    return body + "]}";
}

static Reply handle_api_chat(const Request& request) {
    Reply reply;
    g_chats.fetch_add(1);
    // A client may send owner user text. It may not assign a system or developer role: that role is the
    // harness contract alone. The default answer to such a write is refusal, recorded by name.
    std::string requested_role;
    if (json_field(request.body, "role", requested_role) && requested_role != "user") {
        refuse_record("unauthorized-system-instruction", "/api/chat");
        reply.status = 403;
        reply.body = json_error("role-not-authorized",
                                "the chat surface accepts owner user text, not role " + requested_role);
        return reply;
    }
    std::string text;
    if (!json_field(request.body, "text", text) || trim(text).empty()) {
        reply.status = 400;
        reply.body = json_error("text-absent", "the body carries no text field");
        return reply;
    }
    text = trim(text);
    // The 8,000-byte ceiling that used to sit here (“the message is over 8000 bytes”) was an application
    // invention, not a requirement: nothing downstream asked for it and no register authorised it. It is gone.
    // A long message is now stored in full and sent in full; if the provider refuses it, that refusal names the
    // provider and the message stays stored, so a dependency limit is reported rather than pre-empted.
    // A chat may name a registered document instead of pasting it: the whole document is carried in the prompt
    // with its identity, so the model reads the stored source rather than a paraphrase of it.
    std::string document_id;
    json_field(request.body, "document", document_id);
    if (!document_id.empty()) {
        std::string doc_text, meta;
        if (!document_text(document_id, doc_text, meta)) {
            reply.status = 404;
            reply.body = json_error("document-absent",
                                    document_id + " is not a document this harness holds");
            return reply;
        }
        text = "[governing document " + meta + " — full text follows, nothing truncated]\n\n" + doc_text +
               "\n\n[owner message]\n" + text;
    }
    std::string image;
    json_field(request.body, "image", image);
    if (!image.empty()) {
        bool ok = image.rfind("data:image/", 0) == 0 && image.size() <= 1500000;
        for (size_t i = 0; ok && i < image.size(); ++i) {
            char c = image[i];
            if (!(isalnum(static_cast<unsigned char>(c)) || c == ':' || c == '/' || c == ';' || c == ',' ||
                  c == '+' || c == '=' || c == '-' || c == '_')) ok = false;
        }
        if (ok && image.find(',') == std::string::npos) ok = false;
        if (!ok) {
            reply.status = 400;
            reply.body = json_error("image-invalid", "an image must be a data:image/ URI under 1.5 MB");
            return reply;
        }
    }
    std::string key = read_key();
    if (key.empty()) {
        reply.status = 503;
        reply.body = json_error("model-key-absent",
                                std::string("no key at ") + key_path() +
                                    "; write the TokenRouter key there and send again");
        return reply;
    }
    if (!store_init()) {
        reply.status = 503;
        reply.body = json_error("store-unavailable",
                                std::string("the SQLite store at ") + db_path() +
                                    " cannot be opened; the history would not be kept, so the message is refused");
        return reply;
    }
    // A message may carry its own turn id, so a resend is the same turn instead of a second message. Without one
    // the harness names it. Either way the words are stored once, before the model is asked.
    std::string turn_id;
    json_field(request.body, "turn", turn_id);
    if (!turn_id_ok(turn_id)) turn_id = turn_new_id();
    TurnRow held_turn;
    if (turn_load(turn_id, held_turn)) {
        if (held_turn.state == "failed") {
            // A failed turn is retried under the same id: the words are not stored again, the work is resent.
            turn_write(turn_id, "running", "", "", "", "", held_turn.model, 0);
        } else {
            reply.body = turn_json(held_turn);
            return reply;
        }
    } else {
        if (!repeats_pending_user_row(text)) store_row("user", text, std::string(), turn_id);
        std::string create_failure;
        if (!turn_create(turn_id, text, image, create_failure)) {
            reply.status = 503;
            reply.body = json_error("turn-create-failed", create_failure);
            return reply;
        }
    }
    // The request ends here; the turn does not. This is the difference between a dropped connection and a lost
    // answer: the page follows /api/turn/<id>, which is a stored row, not this socket.
    std::thread(turn_body, turn_id).detach();
    reply.body = "{\"turn\":\"" + json_escape(turn_id) + "\",\"state\":\"running\",\"at\":\"" + utc_iso() + "\"}";
    return reply;
}

// ---------------------------------------------------------------- account pages and handlers
// The sign-in, sign-up and reset pages are real forms. A form posts to this service and the service answers
// with a redirect and the session cookie, or with the same page and an error. Nothing here prints a password
// or a token: the stored value is a hash, and the reset token is printed only by the operator's own command.
static Reply redirect_to(const std::string& location, const std::string& extra = std::string()) {
    Reply reply;
    reply.status = 303;
    reply.type = "text/plain; charset=utf-8";
    reply.body = "";
    reply.extra = "Location: " + location + "\r\n" + extra;
    return reply;
}

static std::string session_cookie(const std::string& token) {
    return "Set-Cookie: hearth_session=" + token +
           "; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=2592000\r\n";
}

static std::string cookie_clear() {
    return "Set-Cookie: hearth_session=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0\r\n";
}

static std::string pending_cookie_clear() {
    return "Set-Cookie: hearth_pending_key=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0\r\n";
}

static Reply auth_reply(const std::string& html, int status) {
    Reply reply;
    reply.status = status;
    reply.type = "text/html; charset=utf-8";
    reply.body = html;
    reply.no_store = true;
    return reply;
}

// **The account pages are writer pages.** `pages/sign-in.html`, `pages/sign-up.html` and `pages/reset.html`
// are emitted by orchestration-devkit's page door from `web/index.pins.json`, checked by
// `page --check` and audited for the family contour. They sit in a subdirectory because the static router serves
// flat names only: a raw template with its server slots unfilled is therefore not reachable. The server reads them
// and fills the slots the pins name; it does not assemble markup.
static bool web_page(const std::string& name, std::string& into) {
    return read_file(g_web + "/pages/" + name, into);
}

static std::string replace_token(std::string text, const std::string& token, const std::string& value) {
    if (token.empty()) return text;
    size_t at = 0;
    while ((at = text.find(token, at)) != std::string::npos) {
        text.replace(at, token.size(), value);
        at += value.size();
    }
    return text;
}

static std::string auth_fill(std::string page, const std::string& error, const std::string& notice,
                             const std::string& username, const std::string& invite = std::string()) {
    // The longer token first: `{{error}}` is a prefix of `{{error_hidden}}`, and replacing it first would leave a
    // broken attribute on the page.
    page = replace_token(page, "{{error_hidden}}", error.empty() ? " hidden" : "");
    page = replace_token(page, "{{error}}", path_escape(error));
    page = replace_token(page, "{{notice_hidden}}", notice.empty() ? " hidden" : "");
    page = replace_token(page, "{{notice}}", path_escape(notice));
    page = replace_token(page, "{{username}}", path_escape(username));
    page = replace_token(page, "{{invite}}", path_escape(invite));
    return page;
}

static Reply auth_view(const std::string& name, int status, const std::string& error = std::string(),
                       const std::string& notice = std::string(), const std::string& username = std::string(),
                       const std::string& invite = std::string()) {
    std::string page;
    if (!web_page(name, page)) {
        Reply reply;
        reply.status = 503;
        reply.type = "text/plain; charset=utf-8";
        reply.body = "page-absent: web/" + name + "\n";
        reply.no_store = true;
        return reply;
    }
    return auth_reply(auth_fill(page, error, notice, username, invite), status);
}

static Reply signin_page(const Request& request, const std::string& error, int status,
                         const std::string& username, const std::string& notice) {
    if (status == 200 && error.empty() && owner_session(request)) return redirect_to("/");
    return auth_view("sign-in.html", status, error, notice, username);
}

static Reply signup_page(const std::string& error, int status, const std::string& invite = std::string()) {
    return auth_view("sign-up.html", status, error, "", "", invite);
}

static Reply reset_page(const std::string& error, int status, const std::string& username) {
    return auth_view("reset.html", status, error, "", username);
}

static Reply handle_signin_form(const Request& request) {
    if (owner_session(request)) return redirect_to("/");
    const std::string username = trim(form_field(request.body, "username"));
    const std::string password = form_field(request.body, "password");
    if (username.empty() || password.empty()) {
        return signin_page(request, "Enter your username and password.", 400, username, "");
    }
    sqlite3* db = db_open();
    if (!db) return signin_page(request, "The account store is not available.", 503, username, "");
    Account account;
    if (!account_by_username(db, username, account)) {
        sqlite3_close(db);
        refuse_record("account-signin-refused", "/sign-in");
        return signin_page(request, "That username or password is not correct.", 401, username, "");
    }
    if (account.status == "disabled") {
        sqlite3_close(db);
        refuse_record("account-disabled", "/sign-in");
        return signin_page(request, "This account is disabled. The operator can enable it.", 403, username, "");
    }
    const std::string now = utc_iso();
    if (!account.locked_until.empty() && account.locked_until > now) {
        sqlite3_close(db);
        refuse_record("account-locked", "/sign-in");
        return signin_page(request,
                           "This account is locked after 5 wrong passwords. Try again after 15 minutes.",
                           403, username, "");
    }
    if (!password_verify(password, account.password_hash)) {
        const int failed = account.failed_attempts + 1;
        sqlite3_stmt* q = nullptr;
        if (failed >= 5) {
            if (sqlite3_prepare_v2(db, "UPDATE accounts SET failed_attempts=0, locked_until=? WHERE id=?",
                                   -1, &q, nullptr) == SQLITE_OK) {
                const std::string until = utc_iso_offset(15 * 60);
                sqlite3_bind_text(q, 1, until.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_int64(q, 2, account.id);
                sqlite3_step(q);
                sqlite3_finalize(q);
            }
        } else if (sqlite3_prepare_v2(db, "UPDATE accounts SET failed_attempts=? WHERE id=?", -1, &q,
                                      nullptr) == SQLITE_OK) {
            sqlite3_bind_int(q, 1, failed);
            sqlite3_bind_int64(q, 2, account.id);
            sqlite3_step(q);
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
        refuse_record("account-signin-refused", "/sign-in");
        const std::string detail = failed >= 5
            ? "This account is locked after 5 wrong passwords. Try again after 15 minutes."
            : "That username or password is not correct.";
        return signin_page(request, detail, failed >= 5 ? 403 : 401, username, "");
    }
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE accounts SET failed_attempts=0, locked_until='', last_login_at=?"
                               " WHERE id=?", -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, account.id);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    const std::string pending_key = pending_signing_key(db, cookie_value(request, "hearth_pending_key"));
    if (!account.signing_key.empty() && !pending_key.empty() && pending_key != account.signing_key) {
        sqlite3_close(db);
        refuse_record("signing-key-already-registered", "/sign-in");
        return signin_page(request, "This account already has a signing key. Use the browser that registered it.", 409, username, "");
    }
    std::string token, expires;
    const bool held = session_create(db, account.id, account.username, token, expires);
    if (held) {
        session_bind_pending_signing_key(db, token, cookie_value(request, "hearth_pending_key"));
    }
    sqlite3_close(db);
    if (!held) return signin_page(request, "The session could not be stored. Try again.", 503, username, "");
    return redirect_to("/", session_cookie(token) + pending_cookie_clear());
}

static Reply handle_signup_form(const Request& request) {
    sqlite3* db = db_open();
    if (!db) return auth_view("sign-up.html", 503, "The account store is not available.");
    if (sqlite3_exec(db, "BEGIN IMMEDIATE", nullptr, nullptr, nullptr) != SQLITE_OK) {
        sqlite3_close(db);
        return auth_view("sign-up.html", 503, "The account store is busy. Try again.");
    }
    const std::string username = trim(form_field(request.body, "username"));
    const std::string password = form_field(request.body, "password");
    const std::string confirm = form_field(request.body, "confirm");
    const std::string invite = trim(form_field(request.body, "invite"));
    std::string problem;
    if (!username_ok(username)) problem = "Use 3 to 32 letters, numbers, dots, dashes or underscores.";
    else if (password.size() < 10 || password.size() > 200) problem = "The password must have 10 to 200 characters.";
    else if (password != confirm) problem = "The passwords do not match.";
    if (!problem.empty()) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        return signup_page(problem, 400, invite);
    }
    const std::string now = utc_iso();
    const std::string invite_hash = sha256_hex(invite);
    std::string invited_name, used_at, expires_at;
    bool have_invite = false;
    sqlite3_stmt* q = nullptr;
    if (!invite.empty() && sqlite3_prepare_v2(db, "SELECT name, used_at, expires_at FROM invites WHERE token_hash = ?",
                                             -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, invite_hash.c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) {
            invited_name = column_text(q, 0);
            used_at = column_text(q, 1);
            expires_at = column_text(q, 2);
            have_invite = true;
        }
        sqlite3_finalize(q);
    }
    if (!have_invite || lower_copy(invited_name) != lower_copy(username)) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        refuse_record("signup-invite-required", "/sign-up");
        return signup_page("invite-required: " + username + " is not invited.", 403, invite);
    }
    if (!used_at.empty()) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        refuse_record("signup-invite-used", "/sign-up");
        return signup_page("invite-used: " + username + " invite has already been used.", 403, invite);
    }
    if (expires_at <= now) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        refuse_record("signup-invite-expired", "/sign-up");
        return signup_page("invite-expired: " + username + " invite has expired.", 403, invite);
    }
    bool claimed = false;
    if (sqlite3_prepare_v2(db, "UPDATE invites SET used_at = ? WHERE token_hash = ?"
                               " AND used_at = '' AND expires_at > ?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, now.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, invite_hash.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, now.c_str(), -1, SQLITE_TRANSIENT);
        claimed = sqlite3_step(q) == SQLITE_DONE && sqlite3_changes(db) == 1;
        sqlite3_finalize(q);
    }
    if (!claimed) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        refuse_record("signup-invite-required", "/sign-up");
        return signup_page("invite-required: " + username + " is not invited.", 403, invite);
    }
    const std::string hash = password_hash(password);
    if (hash.empty()) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        return auth_view("sign-up.html", 503, "The password could not be hashed.", "", "", invite);
    }
    bool inserted = false;
    if (sqlite3_prepare_v2(db, "INSERT INTO accounts(username, password_hash, role, status, failed_attempts,"
                               " locked_until, created_at, last_login_at)"
                               " VALUES(?,?,(SELECT CASE WHEN COUNT(*)=0 THEN 'owner' ELSE 'civilian' END FROM accounts),'active',0,'',?,'')", -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, username.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, hash.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        inserted = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    if (!inserted) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        return signup_page("That username is taken. Choose another.", 409, invite);
    }
    const long long account_id = sqlite3_last_insert_rowid(db);
    std::string token, expires;
    const bool held = session_create(db, account_id, username, token, expires);
    if (held) {
        session_bind_pending_signing_key(db, token, cookie_value(request, "hearth_pending_key"));
    }
    if (!held) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        return auth_view("sign-up.html", 503, "The session could not be stored.", "", "", invite);
    }
    sqlite3_exec(db, "COMMIT", nullptr, nullptr, nullptr);
    sqlite3_close(db);
    return redirect_to("/", session_cookie(token) + pending_cookie_clear());
}

static Reply handle_reset_form(const Request& request) {
    const std::string username = trim(form_field(request.body, "username"));
    const std::string token = trim(form_field(request.body, "token"));
    const std::string password = form_field(request.body, "password");
    const std::string confirm = form_field(request.body, "confirm");
    std::string problem;
    if (password.size() < 10 || password.size() > 200) problem = "The password must have 10 to 200 characters.";
    else if (password != confirm) problem = "The passwords do not match.";
    else if (username.empty() || token.empty()) problem = "Enter the username and the reset token.";
    if (!problem.empty()) return reset_page(problem, 400, username);
    sqlite3* db = db_open();
    if (!db) return reset_page("The account store is not available.", 503, username);
    Account account;
    if (!account_by_username(db, username, account) || account.status == "disabled") {
        sqlite3_close(db);
        refuse_record("reset-token-refused", "/reset");
        return reset_page("That reset token is not valid or has expired.", 401, username);
    }
    const std::string at = utc_iso();
    sqlite3_stmt* q = nullptr;
    bool found = false;
    if (sqlite3_prepare_v2(db, "SELECT 1 FROM reset_tokens WHERE token_hash=? AND account_id=?"
                               " AND used_at='' AND expires_at > ?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, account.id);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        found = sqlite3_step(q) == SQLITE_ROW;
        sqlite3_finalize(q);
    }
    if (!found) {
        sqlite3_close(db);
        refuse_record("reset-token-refused", "/reset");
        return reset_page("That reset token is not valid or has expired.", 401, username);
    }
    const std::string hash = password_hash(password);
    if (hash.empty()) {
        sqlite3_close(db);
        return reset_page("The password could not be hashed.", 503, username);
    }
    if (sqlite3_exec(db, "BEGIN IMMEDIATE", nullptr, nullptr, nullptr) != SQLITE_OK) {
        sqlite3_close(db);
        return reset_page("The account store is busy. Try again.", 503, username);
    }
    bool updated = false;
    if (sqlite3_prepare_v2(db, "UPDATE accounts SET password_hash=?, status='active', failed_attempts=0,"
                               " locked_until='' WHERE id=?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, hash.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, account.id);
        updated = sqlite3_step(q) == SQLITE_DONE && sqlite3_changes(db) == 1;
        sqlite3_finalize(q);
    }
    if (updated && sqlite3_prepare_v2(db, "UPDATE reset_tokens SET used_at=? WHERE account_id=? AND used_at=''",
                                      -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, account.id);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    if (updated && sqlite3_prepare_v2(db, "UPDATE desk_sessions SET revoked_at=? WHERE account_id=?"
                                          " AND revoked_at=''", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, account.id);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_exec(db, updated ? "COMMIT" : "ROLLBACK", nullptr, nullptr, nullptr);
    sqlite3_close(db);
    if (!updated) return reset_page("The password could not be stored. Try again.", 503, username);
    return redirect_to("/sign-in?reset=1");
}

static Reply handle_signout(const Request& request) {
    const std::string token = cookie_value(request, "hearth_session");
    if (!token.empty()) {
        sqlite3* db = db_open();
        if (db) {
            sqlite3_stmt* q = nullptr;
            if (sqlite3_prepare_v2(db, "UPDATE desk_sessions SET revoked_at=? WHERE token_hash=?", -1, &q,
                                   nullptr) == SQLITE_OK) {
                const std::string at = utc_iso();
                sqlite3_bind_text(q, 1, at.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 2, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_step(q);
                sqlite3_finalize(q);
            }
            sqlite3_close(db);
        }
    }
    return redirect_to("/sign-in", cookie_clear());
}

static Reply handle_password(const Request& request) {
    Account account;
    if (!session_user(request, account)) {
        Reply reply;
        reply.status = 401;
        reply.body = json_error("desk-signin-required", "sign in at /sign-in");
        return reply;
    }
    std::string current, next;
    json_field(request.body, "current", current);
    json_field(request.body, "new", next);
    if (next.size() < 10 || next.size() > 200) {
        Reply reply;
        reply.status = 400;
        reply.body = json_error("password-weak", "the new password must have 10 to 200 characters");
        return reply;
    }
    if (!password_verify(current, account.password_hash)) {
        refuse_record("password-current-refused", "/api/password");
        Reply reply;
        reply.status = 403;
        reply.body = json_error("password-current-refused", "the current password is not correct");
        return reply;
    }
    const std::string hash = password_hash(next);
    if (hash.empty()) {
        Reply reply;
        reply.status = 503;
        reply.body = json_error("password-hash-failed", "the password could not be hashed");
        return reply;
    }
    sqlite3* db = db_open();
    if (!db) {
        Reply reply;
        reply.status = 503;
        reply.body = json_error("store-unavailable", "the account store cannot be opened");
        return reply;
    }
    sqlite3_stmt* q = nullptr;
    bool held = false;
    if (sqlite3_prepare_v2(db, "UPDATE accounts SET password_hash=? WHERE id=?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, hash.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, account.id);
        held = sqlite3_step(q) == SQLITE_DONE && sqlite3_changes(db) == 1;
        sqlite3_finalize(q);
    }
    if (held) {
        const std::string keep = sha256_hex(cookie_value(request, "hearth_session"));
        if (sqlite3_prepare_v2(db, "UPDATE desk_sessions SET revoked_at=? WHERE account_id=?"
                                   " AND token_hash<>? AND revoked_at=''", -1, &q, nullptr) == SQLITE_OK) {
            const std::string at = utc_iso();
            sqlite3_bind_text(q, 1, at.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_int64(q, 2, account.id);
            sqlite3_bind_text(q, 3, keep.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_step(q);
            sqlite3_finalize(q);
        }
    }
    sqlite3_close(db);
    Reply reply;
    if (!held) {
        reply.status = 503;
        reply.body = json_error("password-unwritable", "the password could not be stored");
        return reply;
    }
    reply.body = "{\"changed\":true}";
    return reply;
}

static Reply handle_me(const Request& request) {
    Account account;
    if (!session_user(request, account)) {
        Reply reply;
        reply.status = 401;
        reply.body = json_error("desk-signin-required", "sign in at /sign-in");
        return reply;
    }
    Reply reply;
    reply.body = "{\"username\":\"" + json_escape(account.username) + "\",\"role\":\"" +
                 json_escape(account.role) + "\"}";
    return reply;
}

// The model loop of one turn, on its own thread, with no socket attached to it.
static void turn_body(const std::string& turn_id) {
    TurnLease lease(turn_id);
    if (!lease.held) {
        std::fprintf(stderr, "turn %s already has a writer in this process; this entry writes nothing\n",
                     turn_id.c_str());
        return;
    }
    TurnRow turn;
    if (!turn_load(turn_id, turn) || turn.state != "running") {
        std::fprintf(stderr, "turn %s is not running when its body starts\n", turn_id.c_str());
        return;
    }
    const std::string text = turn.text, image = turn.image;
    const int attempts = turn_attempt(turn_id);
    turn_write(turn_id, "running", turn.partial, "", "", "", turn.model, attempts);
    std::string key = read_key();
    if (key.empty()) {
        turn_fail(turn_id, "model-key-absent",
                  std::string("no key at ") + key_path() + "; write the TokenRouter key there and send again");
        return;
    }
    // The turn's own user row is carried in `text`, not read back from the history, so it is injected once.
    std::vector<std::string> rows_for_model;
    for (const std::string& row : history_rows(24)) {
        std::string request_id;
        // A stored row is carried into the request whatever its origin and whatever its words. A sentence the
        // harness once classed as a stop instruction is still an utterance, and the model reads it as one. The
        // only row left out is this turn's own message, which is injected as `text` below.
        if (json_field(row, "request_id", request_id) && request_id == turn_id) continue;
        rows_for_model.push_back(row);
    }
    std::string messages = build_messages(rows_for_model, text, image);
    // Test-only: a probe can read exactly what the model was sent, to show that the civilian decoration in a
    // stored tool row is not folded back into its history. The served unit never sets the variable.
    if (getenv("BASEMENT_CHAT_DUMP")) {
        const std::string dump_path = g_data + "/last-request.json";
        FILE* dump = fopen(dump_path.c_str(), "wb");
        if (dump) {
            fwrite(messages.data(), 1, messages.size(), dump);
            fclose(dump);
        }
    }
    std::string upstream_body;
    int upstream_status = 0;
    std::string failure;
    // The free TokenRouter route admits a request only while its cache-aware engine has room: a cold request
    // under load is refused with 429 "cache-only admission rejected ...", and the same model answers 200 a
    // moment later. Three attempts ride that out; the request stays open, so the page stays pending.
    const int kAttempts = 3;
    std::string content, model, request_id, detail, code;
    // The text a stream carried before it stopped. A 200 whose body is cut mid-JSON still delivered the
    // model's own words; the turn keeps them instead of ending on a "could not be read" sentence.
    std::string partial_text;
    int parse_retry = 0;
    int attempt = 0;
    bool answered = false, exhausted = false, kept_cut = false, rebuilt_cut = false;
    StreamParts last_parts;
    // Test-only hooks: probes/stream-cut.sh runs a second instance with these set, so a real 200 is cut the way
    // the provider cuts one and the recovery path is exercised. The served unit never sets them.
    static const int kTruncateBytes = getenv("BASEMENT_CHAT_TRUNCATE") ? atoi(getenv("BASEMENT_CHAT_TRUNCATE")) : 0;
    static const bool kTruncateAlways = getenv("BASEMENT_CHAT_TRUNCATE_ALWAYS") != nullptr;
    static const bool kEmptyBody = getenv("BASEMENT_CHAT_EMPTY") != nullptr;
    int truncate_left = kTruncateBytes;
    // Calls that have returned but have no post-call statement yet. The model's next words settle them.
    std::vector<std::string> open_events;
    int nudges = 0;
    // How many acts this turn has performed, and the last sentence that promised work instead of doing it.
    // Both feed one rule: a turn that has done nothing cannot be closed on a promise.
    int acts = 0;
    int rounds = 0;
    auto last_partial = std::chrono::steady_clock::now();
    // Each round is one model turn. A round that asks for tools executes them and asks again with their output.
    // There is no ceiling here: the loop ends when the model answers, or when a real failure sets `exhausted` with
    // its own code and its own words. A counter is not a failure, so no counter ends a turn.
    for (rounds = 1; !answered && !exhausted; ++rounds) {
        turn_phase(turn_id, "model");
        // The safe boundary: any instruction recorded since the last round is applied here, before the next
        // model request and therefore before the next consequential operation.
        std::vector<std::string> steered = steer_drain(turn_id, messages);
        // No round is a last round, so every round carries its tools and no round tells the model its budget is
        // spent. The turn keeps working until it answers or a real failure stops it.
        const bool final_round = false;
        std::string payload = wrap_body(messages, true, !final_round);
        steer_applied(steered, sha256_hex(payload));
        bool reached = false;
        for (attempt = 1; attempt <= kAttempts && !reached; ++attempt) {
            upstream_body.clear();
            upstream_status = 0;
            failure.clear();
            detail.clear();
            // The answer is read as it is produced, so the page can show it growing while this request is
            // open. The event carries only the new text; the store still receives one final assistant row.
            StreamParts streamed;
            live_begin();
            bool reached_stream = deepseek_stream_call(
                key, payload, upstream_body, upstream_status, failure,
                [&](const std::string& event) {
                    std::string delta;
                    if (!stream_absorb(event, streamed, delta)) return;
                    live_append(delta);
                    // The page follows the turn row, not this connection: the text it shows growing is read from
                    // the store, so a dropped socket changes nothing about what is being written.
                    auto now = std::chrono::steady_clock::now();
                    if (now - last_partial > std::chrono::milliseconds(500)) {
                        last_partial = now;
                        turn_partial(turn_id, streamed.text);
                    }
                });
            live_end();
            last_parts = streamed;
            partial_text = streamed.text;
            // A streamed reply rebuilds its body from the absorbed parts. A whole reply already arrived in
            // upstream_body (deepseek_stream_call captures it when no `data:` line was seen) and streamed is
            // empty, so rebuilding here would erase it and send the turn down the "unusable" path again.
            if (reached_stream && upstream_status == 200 && (!streamed.calls.empty() || !trim(streamed.text).empty()))
                upstream_body = stream_body(streamed);
            if (kEmptyBody && upstream_status == 200) {
                upstream_body.clear();
                partial_text.clear();
                last_parts = StreamParts();
            }
            if (truncate_left > 0 && upstream_status == 200 && !upstream_body.empty()) {
                const size_t cut = std::min<size_t>(static_cast<size_t>(truncate_left), upstream_body.size());
                upstream_body.resize(upstream_body.size() - cut);
                if (!kTruncateAlways) truncate_left = 0;
            }
            if (!reached_stream) {
                if (attempt < kAttempts) { std::this_thread::sleep_for(std::chrono::seconds(2)); continue; }
                turn_fail(turn_id, "model-unreachable",
                          failure + ", " + std::to_string(kAttempts) + " attempt(s)");
                return;
            }
            if (upstream_status == 200) { reached = true; break; }
            json_field(upstream_body, "message", detail);
            if (detail.empty()) detail = upstream_body.substr(0, 400);
            bool admission = upstream_status == 429 || upstream_status == 502 || upstream_status == 503 ||
                             detail.find("cache-only admission") != std::string::npos;
            if (admission && attempt < kAttempts) {
                std::this_thread::sleep_for(std::chrono::seconds(2 * attempt));
                continue;
            }
            break;
        }
        if (!reached) { exhausted = true; break; }
        size_t at = 0;
        Jv root;
        bool parsed = jparse(upstream_body, at, root);
        if (!parsed) {
            // One fresh request often returns a whole body; that is better than a fragment or a failure.
            // --rounds keeps the round count honest.
            if (parse_retry == 0) {
                parse_retry = 1;
                --rounds;
                std::fprintf(stderr, "retried an unreadable 200\n");
                continue;
            }
            // The absorbed parts are whole even when the body is not: rebuild the message from them, so a call
            // the model made is not lost to a missing brace.
            const std::string rebuilt = stream_body(last_parts);
            size_t at2 = 0;
            if (jparse(rebuilt, at2, root)) {
                upstream_body = rebuilt;
                parsed = true;
                rebuilt_cut = true;
                std::fprintf(stderr, "rebuilt a cut 200 from %zu streamed part(s)\n", last_parts.calls.size());
            }
        }
        if (!parsed) {
            if (!trim(partial_text).empty()) {
                content = partial_text;
                kept_cut = true;
                code = "stream-cut";
                answered = true;
            } else {
                exhausted = true;
                detail = "the response is not JSON";
            }
            break;
        }
        const Jv* choices = root.get("choices");
        const Jv* message = (choices && choices->t == 'a' && !choices->a.empty())
                                ? choices->a[0].get("message")
                                : nullptr;
        if (!message) {
            if (parse_retry == 0) {
                parse_retry = 1;
                --rounds;
                std::fprintf(stderr, "retried an unreadable 200\n");
                continue;
            }
            if (!trim(partial_text).empty()) {
                content = partial_text;
                kept_cut = true;
                code = "stream-cut";
                answered = true;
            } else {
                exhausted = true;
                detail = "the response carries no message";
            }
            break;
        }
        // A successful round clears an earlier empty-answer code, or the turn would finish with the code of a
        // round that did not answer.
        code.clear();
        const Jv* said = message->get("content");
        content.clear();
        if (said && said->t == 's') content = said->s;
        const Jv* calls = message->get("tool_calls");
        // A 200 carrying neither text nor a tool call is an empty completion, not an answer. The provider does
        // return one occasionally; the turn asks again rather than closing on nothing and drawing a blank bubble
        // (measured 2026-12-08: two of four turns were closed with an empty reply).
        if ((!calls || calls->t != 'a' || calls->a.empty()) && trim(content).empty()) {
            // No round is final, so this branch is unreachable and stays only so the shape of the block reads.
            // A provider that answers nothing is retried on the next round instead of losing the turn.
            if (final_round && !trim(partial_text).empty()) {
                content = partial_text;
                kept_cut = true;
                code = "stream-cut";
                answered = true;
                break;
            }
            code = "model-answer-empty";
            detail = "the provider returned an empty answer";
            continue;
        }
        if (calls && calls->t == 'a' && !calls->a.empty()) {
            if (final_round) {
                // Tools were withheld for this round; a provider that ignored that must not run an act past the
                // budget. The acts of the work rounds already landed; close with the words it did send.
                if (!trim(content).empty()) {
                    const std::string raw_final = content;
                    for (const std::string& event_id : open_events) event_prose(event_id, "post", raw_final);
                    open_events.clear();
                    answered = true;
                } else {
                    exhausted = true;
                    detail = "the final round asked for a tool call after tools were withheld";
                }
                break;
            }
            // AP-FB-BC-003 Art. 5.2/5.4: the words the model said in this round are its post-call statement for
            // the calls it made last round and its pre-call statement for the calls it makes now. They are stored
            // as the model's own row and attached to the call events. If it said nothing, the field stays empty
            // and the page reports that the agent gave no prose; the harness does not write the sentence for it.
            const std::string raw_said = (said && said->t == 's') ? said->s : "";
            const std::string said_text = strip_think(raw_said);
            if (!trim(said_text).empty()) {
                for (const std::string& event_id : open_events) event_prose(event_id, "post", raw_said);
                store_row("assistant", said_text, kModel, turn_id);
                open_events.clear();
            }
            turn_phase(turn_id, "tool");
            // The assistant's own tool-call message goes back upstream unchanged, or the next turn has no
            // record of what it asked for.
            std::string assistant = "{\"role\":\"assistant\",\"content\":";
            assistant += trim(said_text).empty() ? "null" : ("\"" + json_escape(said_text) + "\"");
            assistant += ",\"tool_calls\":[";
            for (size_t k = 0; k < calls->a.size(); ++k) {
                const Jv& call = calls->a[k];
                const Jv* id = call.get("id");
                const Jv* fn = call.get("function");
                const Jv* nm = fn ? fn->get("name") : nullptr;
                const Jv* ag = fn ? fn->get("arguments") : nullptr;
                if (k) assistant += ",";
                assistant += "{\"id\":\"" + json_escape(id && id->t == 's' ? id->s : "") +
                             "\",\"type\":\"function\",\"function\":{\"name\":\"" +
                             json_escape(nm && nm->t == 's' ? nm->s : "") + "\",\"arguments\":\"" +
                             json_escape(ag && ag->t == 's' ? ag->s : "{}") + "\"}}";
            }
            assistant += "]}";
            messages += "," + assistant;
            size_t ci = 0;
            for (const Jv& call : calls->a) {
                const Jv* id = call.get("id");
                const Jv* fn = call.get("function");
                const Jv* nm = fn ? fn->get("name") : nullptr;
                const Jv* ag = fn ? fn->get("arguments") : nullptr;
                std::string call_id = id && id->t == 's' ? id->s : "";
                std::string name = nm && nm->t == 's' ? nm->s : "";
                std::string arguments = ag && ag->t == 's' ? ag->s : "{}";
                std::string record;
                // Every call the model asked for runs, and every call gets its own result message. Refusing the
                // second and later calls was measured on 2026-12-10 as the cause of the narrating turn: a request
                // for three commands was answered "Sending `date -u` as the first call." and the turn closed with
                // one act out of three, because the harness would not run the other two calls in the same message
                // and the model filled the gap with sentences. The round's own sentence is attached to the first
                // call, which is the one it was written for; the others carry the same sentence, and the page
                // paints one sentence per round, not one per call.
                ++ci;
                // The raw sentence goes in so event_begin can store the prose without its think tag.
                const std::string event_id = event_begin(turn_id, call_id, name, arguments, raw_said);
                ++acts;
                std::string result = tool_call(name, arguments, record);
                const bool held = record.find(" exit 0 ") != std::string::npos;
                // One writer for the row the page shows, on the same line as the act, or the act disappears
                // from the chat.
                store_tool_act(record, result, call_id, "");
                event_settle(event_id, held ? "held" : "failed", result.substr(0, 600));
                open_events.push_back(event_id);
                messages += ",{\"role\":\"tool\",\"tool_call_id\":\"" + json_escape(call_id) +
                            "\",\"content\":\"" + json_escape(result) + "\"}";
            }
            turn_phase(turn_id, "model");
            continue;
        }
        const std::string raw_answer = content;
        // A text-only round that promises an action but sends no tool call would end the turn on a sentence:
        // "I'll start with the absent path" and nothing done (measured 2026-12-08, turn t-e55961d8…). The model
        // is asked once for the call it announced; it still decides whether to call or to answer.
        std::string lower = content;
        for (char& c : lower) c = static_cast<char>(tolower(static_cast<unsigned char>(c)));
        const bool announces = trim(content).size() < 700 &&
                               (lower.find("i'll ") != std::string::npos ||
                                lower.find("i will ") != std::string::npos ||
                                lower.find("let me ") != std::string::npos ||
                                lower.find("next i") != std::string::npos ||
                                lower.find("now i") != std::string::npos ||
                                lower.find("continuing to") != std::string::npos ||
                                lower.find("i'm going to") != std::string::npos);
        // A sentence that promises work is not the work and is not an answer. The harness used to take the promise
        // after two nudges and store the turn as `done`: two turns are on record that ended exactly that way
        // (t-e55961d86ca78b0e76 "I'll start with the absent path…", t-1796775224-8443 "I'll read the machine's
        // UTC clock…"), both 71 to 78 characters, both with zero acts, so the page showed a finished turn while
        // the work had not started. Two nudges is not a budget for closing a turn. While a round remains the model
        // is asked again; when the rounds are spent the turn closes as a failure that names the promise, so
        // nothing is disguised as a finished turn. The rule is narrow on purpose: a turn that has performed an act
        // keeps its closing sentence as its answer, because "let me summarise" after real work is prose, not a
        // promise to start.
        // A round with no tool call ends the turn. When the turn has done nothing yet, that round is almost
        // always the model saying what it is about to do: measured 2026-12-10 on ten real turns, six of them were
        // stored `done` this way with zero acts and a reply such as "Sending `date -u` as the first call." — the
        // page showed a finished turn and the task had not started. So the first text-only round of a turn that
        // has not acted is treated as a pre-call statement, not as the answer: the model is told once, plainly,
        // what the harness needs, and the turn continues. The second text-only round is taken as its answer,
        // because the model has now been told and a harness cannot keep a model working against its own message.
        const bool pre_call_without_act = acts == 0 && nudges < 1 && !final_round;
        if (pre_call_without_act) {
            ++nudges;
            // The round's words are carried: a sentence that promises work instead of doing it is still an
            // utterance the model produced, so it goes to the store before the harness asks again.
            store_row("assistant", content, kModel, turn_id);
            for (const std::string& event_id : open_events) event_prose(event_id, "post", content);
            open_events.clear();
            messages += ",{\"role\":\"system\",\"content\":\"That round carried no tool call, and this turn "
                        "has not used a tool yet. If the request needs work on the host, make the first tool call "
                        "now. If it is a question that needs no act, answer it in one sentence. Do not describe "
                        "a call you are about to make: make it.\"}";
            turn_phase(turn_id, "model");
            continue;
        }
        if (nudges < 2 && announces) {
            ++nudges;
            store_row("assistant", content, kModel, turn_id);
            for (const std::string& event_id : open_events) event_prose(event_id, "post", content);
            open_events.clear();
            messages += ",{\"role\":\"system\",\"content\":\"You said what you would do but sent no tool call. "
                        "Make the next tool call now. Do not count a call from an earlier turn as done.\"}";
            turn_phase(turn_id, "model");
            continue;
        }
        // The final answer follows the last result, so it is also that call's post-call statement.
        for (const std::string& event_id : open_events) event_prose(event_id, "post", raw_answer);
        open_events.clear();
        // An instruction that arrived while this answer was being written is not allowed to end the turn. The
        // same turn takes one more round and applies it before concluding.
        if (steer_pending(turn_id) > 0) {
            messages += ",{\"role\":\"system\",\"content\":\"A steering instruction from the commissioning "
                        "user arrived while this answer was being written. Do not conclude yet; the next round "
                        "applies it to the remaining work.\"}";
            continue;
        }
        if (rebuilt_cut) code = "stream-cut";
        answered = true;
    }
    if (!answered) {
        // A call that ran stays settled with an empty post-call field: the model never spoke after it, and that
        // is the record. Nothing is rewritten as success.
        open_events.clear();
        // The failure sentence states what the provider sent. It does not name a cause nobody measured: the old
        // text claimed the free route "admits warm requests and rejects cold ones" even for a 200 whose body was
        // empty, and that sentence ended the owner's assignment (turn t-79747567be7e1dad9a, 2026-12-08).
        const std::string body_head = upstream_body.empty()
                                          ? std::string("(the body was empty)")
                                          : ("body starts: " + upstream_body.substr(0, 200));
        // Running out of rounds is not an unreadable reply. The body this loop last read parsed into a message
        // and made a call; saying otherwise described provider bytes nobody had failed to read and hid the real
        // limit behind a cause that was never measured.
        if (code == "model-answer-empty") {
            turn_fail(turn_id, code,
                      "the provider answered status " + std::to_string(upstream_status) +
                          " with no text and no tool call in all " + std::to_string(rounds - 1) +
                          " round(s); nothing was stored as an answer, and the turn can be retried under the "
                          "same id");
        } else if (!failure.empty()) {
            turn_fail(turn_id, "model-unreachable",
                      "the stream to the provider failed: " + failure + "; nothing was stored as an answer, and "
                      "the turn can be retried under the same id");
        } else if (!detail.empty()) {
            turn_fail(turn_id, "model-response-unusable",
                      "the provider answered status " + std::to_string(upstream_status) + ": " + detail +
                          "; " + body_head);
        } else {
            turn_fail(turn_id, "model-response-unusable",
                      "the provider answered status " + std::to_string(upstream_status) +
                          " and the reply could not be read as a message; " + body_head);
        }
        return;
    }
    // The model this row is labelled with is the one the token names, because that is what was requested and
    // what the key is entitled to. The provider answers with its own alias for the same route (the free suffix
    // is dropped in the echo), and storing that echo made a stored row claim a model nobody asked for.
    model = kModel;
    json_field(upstream_body, "id", request_id);
    store_row("assistant", content, model, request_id);
    // The same turn lands in two memory planes as well as the message list: working memory holds the
    // objective being pursued, episodic memory what happened and how it turned out.
    std::string plane_digest;
    plane_write("working", "objective", text, "", plane_digest);
    plane_write("episodic", request_id.empty() ? utc_iso() : request_id, text, content.substr(0, 400),
                plane_digest);
    // One model field, naming the model the token asks for. Two were written here by mistake, and a JSON object
    // with a repeated key is exactly the kind of thing a client parses differently.
    // The answer is committed to the turn row before anything else happens: a restart that arrived with the
    // answer still only in this thread's memory would lose it, and the turn row is what the page follows.
    // `code` marks a stream that ended early: the text is the model's own, and the page says so. A whole answer
    // carries no code.
    turn_settle(turn_id, "done", content, "", kept_cut ? "stream-cut" : code, model, attempts);
    turn_redeploy_if_staged(turn_id);
}

// ---- BASEMENT-0008: civilian sessions, subagents and a task loop -------------------------
//
// Ala's sentence: a civilian session with its own declared name, a subagent route a session can
// spawn, a task loop, and a session-signed collab post. Four borrowed parts, each carried where it
// belongs rather than copied whole:
//
//   * dialin (popit-shell/dialin.py) verifies a package before it reads any row. Here a name is
//     written once and read back before it is used, so a session never runs under a name the store
//     did not keep.
//   * astra_effort (Docs-A/core/astra_effort.rs) is an effort policy, not a capability. Its budget
//     is carried as a real table, so a task states what it may spend instead of a model deciding.
//   * the chunk streamer (shploingus-clean clean-room/src/stream.rs) keeps one membership law and a
//     residency cap. A session tree keeps the law (a child names one parent) and lifts the cap,
//     because a deep tree is the point and a cap would refuse the work rather than bound it.
//   * openlock's toast is a surface. A collab post is a row first, and a surface reads it. The
//     toast is never the transport.
//
// Every route below sits behind the desk gate that already guards /api/turn and /api/events, so a
// request without a signed-in session is refused before it reaches this code.

struct EffortBudget {
    const char* level;
    int iterations;
    int max_tokens;
    int replans;
    bool verify;
};

static const EffortBudget kEffortBudgets[] = {
    {"low", 1, 96, 0, false},
    {"medium", 2, 160, 1, false},
    {"high", 4, 256, 2, true},
    {"xhigh", 8, 384, 4, true},
    {"max", 16, 512, 8, true},
};

static const EffortBudget* effort_budget(const std::string& level) {
    for (const EffortBudget& budget : kEffortBudgets) {
        if (level == budget.level) return &budget;
    }
    return nullptr;
}

static bool civilian_store_ready(sqlite3* db) {
    // No parent cap: a child names one parent, and the tree may go as deep as the work needs.
    exec(db, "CREATE TABLE IF NOT EXISTS civilians(name TEXT PRIMARY KEY, parent TEXT NOT NULL DEFAULT '',"
             " account TEXT NOT NULL DEFAULT '', effort TEXT NOT NULL DEFAULT 'medium',"
             " at TEXT NOT NULL, turn TEXT NOT NULL DEFAULT '')");
    return true;
}

static bool civilian_named(const std::string& name) {
    if (name.empty() || name.size() > 64) return false;
    for (char c : name) {
        const bool ok = (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-' || c == '_';
        if (!ok) return false;
    }
    return true;
}

// dialin's rule: verify before you read. A name is written, then read back, then used.
static bool civilian_register(const std::string& name, const std::string& parent,
                              const std::string& account, const std::string& effort,
                              std::string& detail) {
    if (!civilian_named(name)) { detail = "a name is 1..64 of a-z, 0-9, - and _"; return false; }
    const EffortBudget* budget = effort_budget(effort);
    if (!budget) { detail = "effort must be low, medium, high, xhigh or max"; return false; }
    sqlite3* db = db_open();
    if (!db) { detail = "the store is not open"; return false; }
    civilian_store_ready(db);
    sqlite3_stmt* q = nullptr;
    const char* sql = "INSERT INTO civilians(name, parent, account, effort, at) VALUES(?,?,?,?,?)"
                      " ON CONFLICT(name) DO UPDATE SET effort=excluded.effort";
    if (sqlite3_prepare_v2(db, sql, -1, &q, nullptr) != SQLITE_OK) {
        sqlite3_close(db);
        detail = "the civilians table refused the statement";
        return false;
    }
    const std::string at = utc_iso();
    sqlite3_bind_text(q, 1, name.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(q, 2, parent.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(q, 3, account.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(q, 4, effort.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(q, 5, at.c_str(), -1, SQLITE_TRANSIENT);
    const bool wrote = sqlite3_step(q) == SQLITE_DONE;
    sqlite3_finalize(q);
    if (!wrote) { sqlite3_close(db); detail = "the store refused the row"; return false; }
    q = nullptr;
    bool found = false;
    if (sqlite3_prepare_v2(db, "SELECT name FROM civilians WHERE name = ?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, name.c_str(), -1, SQLITE_TRANSIENT);
        found = sqlite3_step(q) == SQLITE_ROW;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    if (!found) { detail = "the row did not read back"; return false; }
    detail = "name=" + name + " parent=" + parent + " effort=" + effort + " at=" + at;
    return true;
}

static std::string civilian_list_json() {
    std::string body = "{\"civilians\":[";
    sqlite3* db = db_open();
    bool first = true;
    if (db) {
        civilian_store_ready(db);
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT name, parent, account, effort, at, turn FROM civilians"
                                   " ORDER BY at", -1, &q, nullptr) == SQLITE_OK) {
            while (sqlite3_step(q) == SQLITE_ROW) {
                const auto text = [&](int column) {
                    const unsigned char* value = sqlite3_column_text(q, column);
                    return value ? std::string(reinterpret_cast<const char*>(value)) : std::string();
                };
                if (!first) body += ",";
                first = false;
                body += "{\"name\":\"" + json_escape(text(0)) + "\",\"parent\":\"" + json_escape(text(1)) +
                        "\",\"account\":\"" + json_escape(text(2)) + "\",\"effort\":\"" + json_escape(text(3)) +
                        "\",\"at\":\"" + json_escape(text(4)) + "\",\"turn\":\"" + json_escape(text(5)) + "\"}";
            }
            sqlite3_finalize(q);
        }
        sqlite3_close(db);
    }
    body += "]}";
    return body;
}

static Reply civilian_route(const Request& request) {
    Reply reply;
    reply.request_digest = blake3_hex(request.body);
    reply.no_store = true;

    if (request.method == "GET" && request.path == "/api/civilian") {
        reply.body = civilian_list_json();
        return reply;
    }

    if (request.method == "POST" && request.path == "/api/civilian") {
        std::string name, parent, effort;
        json_field(request.body, "name", name);
        json_field(request.body, "parent", parent);
        json_field(request.body, "effort", effort);
        if (effort.empty()) effort = "medium";
        std::string detail;
        if (!parent.empty() && !civilian_named(parent)) {
            reply.status = 400;
            reply.body = json_error("civilian-parent-invalid", "a parent is 1..64 of a-z, 0-9, - and _");
            return reply;
        }
        if (!civilian_register(name, parent, "session", effort, detail)) {
            refuse_record("civilian-name-refused", request.path);
            reply.status = 400;
            reply.body = json_error("civilian-name-refused", detail);
            return reply;
        }
        const EffortBudget* budget = effort_budget(effort);
        reply.status = parent.empty() ? 201 : 201;
        reply.body = "{\"name\":\"" + json_escape(name) + "\",\"parent\":\"" + json_escape(parent) +
                     "\",\"effort\":\"" + json_escape(effort) +
                     "\",\"iterations\":" + std::to_string(budget->iterations) +
                     ",\"max_tokens\":" + std::to_string(budget->max_tokens) +
                     ",\"replans\":" + std::to_string(budget->replans) +
                     ",\"verify\":" + std::string(budget->verify ? "true" : "false") + "}";
        return reply;
    }

    // A task is a real turn, and its budget comes from the table rather than from the model.
    if (request.method == "POST" && request.path.rfind("/api/civilian/", 0) == 0) {
        const std::string rest = request.path.substr(std::string("/api/civilian/").size());
        const size_t slash = rest.find('/');
        const std::string name = slash == std::string::npos ? rest : rest.substr(0, slash);
        const std::string verb = slash == std::string::npos ? std::string() : rest.substr(slash + 1);
        if (!civilian_named(name)) {
            reply.status = 400;
            reply.body = json_error("civilian-name-invalid", "name the session, one name per request");
            return reply;
        }
        std::string text, child, effort;
        json_field(request.body, "text", text);
        json_field(request.body, "name", child);
        json_field(request.body, "effort", effort);

        std::string detail;
        if (verb == "subagent") {
            if (child.empty()) child = name + "-sub";
            if (!civilian_register(child, name, "session", effort.empty() ? "medium" : effort, detail)) {
                refuse_record("civilian-subagent-refused", request.path);
                reply.status = 400;
                reply.body = json_error("civilian-subagent-refused", detail);
                return reply;
            }
            reply.status = 201;
            reply.body = "{\"subagent\":\"" + json_escape(child) + "\",\"parent\":\"" + json_escape(name) + "\"}";
            return reply;
        }

        if (verb == "task") {
            if (trim(text).empty()) {
                reply.status = 400;
                reply.body = json_error("civilian-task-empty", "a task needs text");
                return reply;
            }
            const EffortBudget* budget = effort_budget(effort.empty() ? "medium" : effort);
            if (!budget) {
                reply.status = 400;
                reply.body = json_error("civilian-effort-unknown", "effort must be low, medium, high, xhigh or max");
                return reply;
            }
            const std::string for_model = "[civilian session " + name + ", effort " + budget->level +
                ", up to " + std::to_string(budget->iterations) + " tool iterations, " +
                std::to_string(budget->replans) + " replans] " + trim(text);
            const std::string turn_id = turn_new_id();
            store_row("user", for_model, std::string(), turn_id);
            std::string failure;
            if (!turn_create(turn_id, for_model, std::string(), failure)) {
                reply.status = 500;
                reply.body = json_error("civilian-task-refused", failure);
                return reply;
            }
            sqlite3* db = db_open();
            if (db) {
                sqlite3_stmt* q = nullptr;
                if (sqlite3_prepare_v2(db, "UPDATE civilians SET turn = ? WHERE name = ?", -1, &q, nullptr) == SQLITE_OK) {
                    sqlite3_bind_text(q, 1, turn_id.c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 2, name.c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_step(q);
                    sqlite3_finalize(q);
                }
                sqlite3_close(db);
            }
            reply.status = 202;
            reply.body = "{\"session\":\"" + json_escape(name) + "\",\"turn\":\"" + json_escape(turn_id) +
                         "\",\"effort\":\"" + budget->level + "\",\"iterations\":" +
                         std::to_string(budget->iterations) + "}";
            return reply;
        }

        // A session-signed collab post. The bridge path above is untouched; this one is refused
        // unless the poster is a registered civilian, so a name in the body is never authority.
        if (verb == "collab") {
            if (trim(text).empty()) {
                reply.status = 400;
                reply.body = json_error("collab-body-absent", "a collab post needs text");
                return reply;
            }
            sqlite3* db = db_open();
            bool known = false;
            if (db) {
                civilian_store_ready(db);
                sqlite3_stmt* q = nullptr;
                if (sqlite3_prepare_v2(db, "SELECT name FROM civilians WHERE name = ?", -1, &q, nullptr) == SQLITE_OK) {
                    sqlite3_bind_text(q, 1, name.c_str(), -1, SQLITE_TRANSIENT);
                    known = sqlite3_step(q) == SQLITE_ROW;
                    sqlite3_finalize(q);
                }
                sqlite3_close(db);
            }
            if (!known) {
                refuse_record("collab-poster-unknown", request.path);
                reply.status = 403;
                reply.body = json_error("collab-poster-unknown", name + " is not a registered civilian");
                return reply;
            }
            const std::string id = "col-" + sha256_hex(name + "|" + trim(text) + "|" + utc_iso()).substr(0, 12);
            const std::string turn_id = turn_new_id();
            const std::string for_model = "[civilian " + name + " to the desk, not Ala, the owner] " + trim(text);
            store_row("desk", trim(text), std::string(), turn_id, "civilian");
            std::string failure;
            turn_create(turn_id, for_model, std::string(), failure);
            db = db_open();
            if (db) {
                sqlite3_stmt* q = nullptr;
                if (sqlite3_prepare_v2(db, "INSERT OR REPLACE INTO collab(id, from_agent, to_agent, text, turn, at,"
                                           " origin_body, origin_controller, origin_evidence, speaker)"
                                           " VALUES(?,?,?,?,?,?,?,?,?,?)", -1, &q, nullptr) == SQLITE_OK) {
                    const std::string at = utc_iso();
                    sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 2, name.c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 3, kModelAgent, -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 4, trim(text).c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 5, turn_id.c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 6, at.c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 7, trim(text).c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 8, "civilian", -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 9, "BASEMENT-0008", -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(q, 10, name.c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_step(q);
                    sqlite3_finalize(q);
                }
                sqlite3_close(db);
            }
            reply.status = 202;
            reply.body = "{\"collab\":\"" + json_escape(id) + "\",\"from\":\"" + json_escape(name) +
                         "\",\"turn\":\"" + json_escape(turn_id) + "\",\"controller\":\"civilian\"}";
            return reply;
        }

        reply.status = 404;
        reply.body = json_error("civilian-route-unknown", "POST /api/civilian/<name>/task|subagent|collab");
        return reply;
    }

    reply.status = 404;
    reply.body = json_error("civilian-route-unknown", request.method + " " + request.path);
    return reply;
}

static Reply route(const Request& request) {
    Reply reply;
    const std::string request_digest = blake3_hex(request.body);
    reply.request_digest = request_digest;

    // The account pages are the only HTML this service renders itself. They are answered before the desk gate
    // because a person with no session is exactly who needs them. A signed-in visitor to /sign-in goes home.
    if (request.method == "GET" && request.path == "/sign-in") {
        return signin_page(request, "", 200, "",
                           query_value(request.query, "reset") == "1"
                               ? "Password reset. Sign in with the new password." : "");
    }
    if (request.method == "POST" && request.path == "/sign-in") return handle_signin_form(request);
    if (request.method == "GET" && request.path == "/sign-up") {
        return signup_page("", 200, query_value(request.query, "invite"));
    }
    if (request.method == "POST" && request.path == "/sign-up") return handle_signup_form(request);
    if (request.method == "GET" && request.path == "/reset") return reset_page("", 200, "");
    if (request.method == "POST" && request.path == "/reset") return handle_reset_form(request);
    if (request.method == "POST" && request.path == "/api/signout") return handle_signout(request);

    // The one route that answers before a session, exactly as /sign-in and /sign-up do. It is signed by the
    // key it installs; with no session cookie it stores that public key as pending, sets a pending cookie and
    // does nothing else. It cannot read desk data, create a session or raise authority: the key is bound to a
    // session only by the account form that creates one and carries the cookie, and every protected route
    // after that still verifies the session's signature.
    if (request.method == "POST" && request.path == "/api/session/key") {
        std::string signing_key;
        json_field(request.body, "signing_key", signing_key);
        if (signing_key.empty()) {
            reply.status = 400;
            reply.body = json_error("session-key-incomplete", "send {\"signing_key\":\"<base64 SPKI>\"}");
            return reply;
        }
        EVP_PKEY* key = public_key_from_spki_b64(signing_key);
        if (!key) {
            reply.status = 400;
            reply.body = json_error("session-key-invalid", "signing_key is not a base64 Ed25519 SPKI");
            return reply;
        }
        const std::string fingerprint = public_key_fingerprint(key);
        EVP_PKEY_free(key);
        SignatureCheck check = verify_request(request, signing_key);
        if (!check.ok) {
            refuse_record(check.code, request.path);
            reply.status = check.status;
            reply.body = json_error(check.code.c_str(), check.detail);
            return reply;
        }
        std::string error;
        if (!session_signing_key_set(request, signing_key, error)) {
            refuse_record(error, request.path);
            reply.status = error == "signing-key-already-registered" ? 409 : 401;
            reply.body = json_error(error.c_str(), error == "signing-key-already-registered"
                ? "this account already has a signing key; one key per account"
                : "sign in at /sign-in");
            return reply;
        }
        const bool pending = cookie_value(request, "hearth_session").empty();
        if (pending) {
            reply.extra += "Set-Cookie: hearth_pending_key=" + signing_key +
                           "; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=900\r\n";
        }
        reply.body = "{\"registered\":true,\"pending\":" + std::string(pending ? "true" : "false") +
                     ",\"fingerprint\":\"" + json_escape(fingerprint) + "\"}";
        return reply;
    }

    // A life rotates its own key, signed by the key it holds now. `verify_request` with no body key verifies
    // against the account's current key, so any other signer is refused at `signature-key` before the swap.
    if (request.method == "POST" && request.path == "/api/session/key/rotate") {
        std::string new_key;
        json_field(request.body, "signing_key", new_key);
        if (new_key.empty()) {
            reply.status = 400;
            reply.body = json_error("session-key-incomplete", "send {\"signing_key\":\"<base64 SPKI>\"}");
            return reply;
        }
        EVP_PKEY* key = public_key_from_spki_b64(new_key);
        if (!key) {
            reply.status = 400;
            reply.body = json_error("session-key-invalid", "signing_key is not a base64 Ed25519 SPKI");
            return reply;
        }
        const std::string new_fingerprint = public_key_fingerprint(key);
        EVP_PKEY_free(key);
        SignatureCheck check = verify_request(request, "");
        if (!check.ok) {
            refuse_record(check.code, request.path);
            reply.status = check.status;
            reply.body = json_error(check.code.c_str(), check.detail);
            return reply;
        }
        std::string old_fingerprint, error;
        if (!rotate_session_signing_key(request, new_key, old_fingerprint, error)) {
            refuse_record(error, request.path);
            reply.status = error == "desk-signin-required" ? 401 : 409;
            reply.body = json_error(error.c_str(), "only the holder of the current key may rotate it");
            return reply;
        }
        reply.body = "{\"rotated\":true,\"old_fingerprint\":\"" + json_escape(old_fingerprint) +
                     "\",\"new_fingerprint\":\"" + json_escape(new_fingerprint) + "\"}";
        return reply;
    }

    // The owner desk gate. Only the bridge's origin-checked desk message and the page's own contour/audio reports
    // are answered without a session. Every other write, and every owner read, is 401 with the same code.
    const bool bridge_post = request.method == "POST" && request.path == "/api/collab";
    // Only the read of the refusal list is public. The page's own refusal and audio reports are writes and
    // need the owner session and its signature; the old no-session bypass was a second door.
    const bool page_audit = request.method == "GET" && request.path == "/api/refuse";
    const bool owner_read = request.path == "/api/history" || request.path == "/api/live" ||
                            request.path == "/api/events" || request.path == "/api/me" ||
                            request.path.rfind("/api/turn", 0) == 0 ||
                            request.path.rfind("/api/collab", 0) == 0 ||
                            request.path.rfind("/api/plane", 0) == 0 ||
                            request.path.rfind("/api/document", 0) == 0 ||
                            request.path.rfind("/api/assignment", 0) == 0;
    // The same bridge key that wrote a collab row can read it back. Without this the row is
    // write-only: `owner_read` below covers `/api/collab`, and nothing mints a desk code any
    // more (`:1398`, and `:5454` removes the file at startup), so the peer that the row is
    // addressed to has no read path at all. Measured 2026-12-10 from the Debian host: a fresh
    // cookie jar and a signed GET both answered 401 `desk-signin-required`. The row still keeps
    // `turn` NULL, so a bridge message is never received as the owner's own line.
    const bool bridge_get = request.method == "GET" && request.path.rfind("/api/collab", 0) == 0;
    if (!bridge_post && !bridge_get && !page_audit && (request.method == "POST" || owner_read) &&
        !owner_session(request)) {
        refuse_record("desk-signin-required", request.path);
        reply.status = 401;
        reply.body = json_error("desk-signin-required", "this surface needs an owner session; sign in at /sign-in");
        return reply;
    }

    // Every protected request carries an Ed25519 signature over method, path, query and the exact body. The
    // key is the session's registered key, or the bridge key for /api/collab. A controller name is metadata.
    if (needs_signature(request)) {
        SignatureCheck check = verify_request(request, "");
        if (!check.ok) {
            refuse_record(check.code, request.path);
            reply.status = check.status;
            reply.body = json_error(check.code.c_str(), check.detail);
            return reply;
        }
    }

    if (request.method == "POST" && request.path == "/api/password") return handle_password(request);
    if (request.method == "GET" && request.path == "/api/me") return handle_me(request);

    if (request.method == "GET" && request.path == "/health") {
        const bool key_present = !read_key().empty();
        const std::string key_refusal = key_present ? "null" : "\"tokenrouter-refused\"";
        const std::string key_detail = key_present ? "null"
            : ("\"no TokenRouter key at " + path_escape(key_path()) + "\"");
        reply.body = std::string("{\"held\":true,\"schema\":\"") + kIdentitySchema +
                     "\",\"name\":\"" + kName +
                     "\",\"transport\":\"openssl-tls\",\"provider\":\"tokenrouter\","
                     "\"model\":\"" + kModel + "\",\"key\":" +
                     (key_present ? "true" : "false") +
                     ",\"refusal\":" + key_refusal + ",\"detail\":" + key_detail + ",\"chats\":" +
                     std::to_string(g_chats.load()) + ",\"agent\":\"" + agent_id() +
                     "\",\"contract_sha256\":\"" + g_contract_sha256 + "\",\"contract_bytes\":" +
                     std::to_string(g_contract_text.size()) + ",\"tools\":" + tool_names_json() +
                     ",\"turns\":" + turn_runtime_json() + ",\"desktop_link\":\"" +
                     ([&] {
                         std::string state;
                         if (!read_file("/run/popit-desktop-link", state)) return std::string("unknown");
                         state = trim(state);
                         return state.empty() ? std::string("unknown") : state;
                     })() + "\",\"assignments\":" + assignment_runtime_json() + "}";
        return reply;
    }
    if (request.method == "GET" && request.path == "/identity.json") {
        std::string pem;
        read_file(g_data + "/hearth-cert.pem", pem);
        reply.body = std::string("{\"schema\":\"") + kIdentitySchema + "\",\"name\":\"" + kName +
                     "\",\"origin\":\"" + g_origin + "\",\"fingerprint_sha256\":\"" +
                     g_fingerprint + "\",\"blake3_der\":\"" + g_blake3 +
                     "\",\"signing_public_key\":\"" + g_signing_public_b64 +
                     "\",\"signing_key_fingerprint\":\"" + g_signing_fingerprint +
                     "\",\"signing_scheme\":\"ed25519-blake3/1" +
                     "\",\"subject_alt_name\":\"" + json_escape(subject_alt_name(pem)) +
                     "\",\"certificate_file\":\"" + json_escape(g_cert_file) +
                     "\",\"certificate_route\":\"/hearth.cer" +
                     "\",\"note\":\"Compare this fingerprint with the one the server printed when it "
                     "started. The page cannot prove its own certificate; the installed certificate "
                     "is the proof.\"}";
        return reply;
    }
    if (request.method == "GET" && (request.path == "/ca.cer" || request.path == "/ca.pem" ||
                                    request.path == "/hearth.cer")) {
        std::string der;
        if (!read_file(g_data + "/hearth.der", der) || der.empty()) {
            reply.status = 404;
            reply.body = json_error("certificate-absent", "the server has not written its certificate yet");
        } else {
            reply.type = "application/x-x509-ca-cert";
            reply.no_store = false;
            reply.extra = "Content-Disposition: attachment; filename=\"hearth.cer\"\r\n";
            reply.body = der;
        }
        return reply;
    }
    // The text of the round that is running, sampled by the page while the turn is open. Read-only, no
    // authority, and nothing is stored: the final assistant row is still the only record of an answer.
    if (request.method == "GET" && request.path == "/api/live") {
        std::lock_guard<std::mutex> held(g_live_mutex);
        reply.no_store = true;
        reply.body = "{\"open\":" + std::string(g_live_open ? "true" : "false") + ",\"seq\":" +
                     std::to_string(g_live_seq) + ",\"text\":\"" + json_escape(g_live_text) + "\"}";
        return reply;
    }
    // FWCA-001-B: an authenticated user instruction that revises a running turn. It is stored before it is
    // delivered, the turn id is unchanged, and the same key with the same text returns the same row.
    if (request.method == "POST" && request.path.rfind("/api/turn/", 0) == 0 &&
        request.path.size() > 16 && request.path.compare(request.path.size() - 6, 6, "/steer") == 0) {
        const std::string turn_id = request.path.substr(10, request.path.size() - 16);
        std::string steer_id, text;
        json_field(request.body, "steer", steer_id);
        json_field(request.body, "text", text);
        text = trim(text);
        if (!turn_id_ok(steer_id)) {
            reply.status = 400;
            reply.body = json_error("steer-key-invalid", "send {\"steer\":\"st-<id>\",\"text\":\"…\"}");
            return reply;
        }
        if (text.empty()) {
            reply.status = 400;
            reply.body = json_error("steer-empty", "the instruction has no text");
            return reply;
        }
        if (text.size() > 4000) {
            reply.status = 400;
            reply.body = json_error("steer-too-long", "the instruction is longer than 4000 bytes");
            return reply;
        }
        TurnRow turn;
        if (!turn_load(turn_id, turn)) {
            reply.status = 404;
            reply.body = json_error("turn-absent", turn_id + " is not a turn this harness holds");
            return reply;
        }
        if (turn.state != "running") {
            reply.status = 409;
            reply.body = json_error("turn-not-running",
                                    "turn " + turn_id + " is " + turn.state + "; steering cannot create work");
            return reply;
        }
        SteerRow held;
        if (steer_load(steer_id, held)) {
            if (held.turn == turn_id && held.text == text) {
                reply.body = steer_ack(held, true);
                return reply;
            }
            const std::string refusal = steer_id + "-refused-" + sha256_hex(text + "|" + held.digest).substr(0, 8);
            steer_insert(refusal, turn_id, text, sha256_hex(text), "refused",
                         "the key was reused with a different payload; the first payload is " + held.digest);
            reply.status = 409;
            reply.body = json_error("steer-conflict",
                                    "steer key " + steer_id + " already holds a different payload");
            return reply;
        }
        if (!steer_insert(steer_id, turn_id, text, sha256_hex(text), "recorded", "")) {
            reply.status = 500;
            reply.body = json_error("steer-store-failed", "the instruction could not be stored");
            return reply;
        }
        SteerRow row;
        steer_load(steer_id, row);
        reply.body = steer_ack(row, false);
        return reply;
    }
    if (request.method == "GET" && request.path.rfind("/api/turn/", 0) == 0 &&
        request.path.size() > 19 && request.path.compare(request.path.size() - 9, 9, "/steering") == 0) {
        const std::string turn_id = request.path.substr(10, request.path.size() - 19);
        const int after = static_cast<int>(query_number(request.query, "after"));
        std::string body = "{\"turn\":\"" + json_escape(turn_id) + "\",\"steering\":[";
        bool first = true;
        sqlite3* db = db_open();
        if (db) {
            sqlite3_stmt* q = nullptr;
            if (sqlite3_prepare_v2(db, "SELECT rowid, id, turn, text, digest, state, at, delivered_at, applied_at,"
                                       " request_digest, note FROM steering WHERE turn = ? AND rowid > ?"
                                       " ORDER BY rowid", -1, &q, nullptr) == SQLITE_OK) {
                sqlite3_bind_text(q, 1, turn_id.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_int(q, 2, after);
                while (sqlite3_step(q) == SQLITE_ROW) {
                    SteerRow r;
                    r.seq = sqlite3_column_int64(q, 0);
                    r.id = column_text(q, 1);
                    r.turn = column_text(q, 2);
                    r.text = column_text(q, 3);
                    r.digest = column_text(q, 4);
                    r.state = column_text(q, 5);
                    r.at = column_text(q, 6);
                    r.delivered_at = column_text(q, 7);
                    r.applied_at = column_text(q, 8);
                    r.request_digest = column_text(q, 9);
                    r.note = column_text(q, 10);
                    if (!first) body += ",";
                    body += steer_json(r);
                    first = false;
                }
                sqlite3_finalize(q);
            }
            sqlite3_close(db);
        }
        body += "]}";
        reply.no_store = true;
        reply.body = body;
        return reply;
    }
    // BASEMENT-0008: civilian sessions, subagents, tasks and session-signed collab.
    if (request.path == "/api/civilian" || request.path.rfind("/api/civilian/", 0) == 0) {
        return civilian_route(request);
    }

    // A turn is the durable unit behind one message: the page follows this row instead of holding one connection
    // open for the whole model loop, so a dropped socket, a reload or a restart resumes the same answer.
    if (request.method == "GET" && request.path.rfind("/api/turn/", 0) == 0) {
        const std::string id = request.path.substr(std::string("/api/turn/").size());
        TurnRow turn;
        reply.no_store = true;
        if (!turn_load(id, turn)) {
            reply.status = 404;
            reply.body = json_error("turn-absent", id + " is not a turn this harness holds");
            return reply;
        }
        reply.body = turn_json(turn);
        return reply;
    }
    if (request.method == "GET" && request.path == "/api/turn") {
        reply.no_store = true;
        reply.body = turn_latest_running_json();
        return reply;
    }
    // AP-FB-BC-003 Art. 7.4: current activity and its history are the same rows, so a refresh or a reconnect
    // reads what actually happened instead of starting a new account of it. `after` is the last seq the caller
    // holds; `turn` narrows the list to one assignment.
    if (request.method == "GET" && request.path == "/api/events") {
        reply.no_store = true;
        reply.body = events_json(query_value(request.query, "turn"),
                                 query_number(request.query, "after"),
                                 static_cast<int>(query_number(request.query, "limit")));
        return reply;
    }
    // Art. 6.3: the page reports what the browser did with the chime, so the event says whether the sound was
    // heard, was blocked by the browser, or was turned off on purpose. An intentional mute is a preference, not
    // an audio failure (Art. 6.8).
    if (request.method == "POST" && request.path.rfind("/api/event/", 0) == 0) {
        const std::string rest = request.path.substr(std::string("/api/event/").size());
        const size_t slash = rest.find('/');
        const std::string id = rest.substr(0, slash);
        const std::string verb = slash == std::string::npos ? std::string() : rest.substr(slash + 1);
        if (verb != "audio" || id.empty()) {
            reply.status = 404;
            reply.body = json_error("event-route-unknown", "POST /api/event/<id>/audio");
            return reply;
        }
        std::string status, reason, phase, kind;
        json_field(request.body, "status", status);
        json_field(request.body, "reason", reason);
        json_field(request.body, "phase", phase);
        json_field(request.body, "kind", kind);
        if (status != "played" && status != "blocked" && status != "off" && status != "unavailable") {
            reply.status = 400;
            reply.body = json_error("audio-status-unknown",
                                    "send {\"status\":\"played|blocked|off|unavailable\",\"reason\":\"…\"}");
            return reply;
        }
        if (phase.empty()) phase = "invoke";
        if (phase != "invoke" && phase != "settle") {
            reply.status = 400;
            reply.body = json_error("audio-phase-unknown", "phase must be invoke or settle");
            return reply;
        }
        if (kind.empty()) kind = phase == "settle" ? "done" : "invoke";
        if (kind != "invoke" && kind != "done" && kind != "fail" && kind != "recover" &&
            kind != "interrupt" && kind != "unknown") {
            reply.status = 400;
            reply.body = json_error("audio-kind-unknown", "kind must name a chime tone");
            return reply;
        }
        if (!event_audio(id, phase, kind, status, reason)) {
            reply.status = 404;
            reply.body = json_error("event-absent", id + " is not an event this harness holds");
            return reply;
        }
        reply.body = "{\"event\":\"" + json_escape(id) + "\",\"phase\":\"" + json_escape(phase) +
                     "\",\"kind\":\"" + json_escape(kind) + "\",\"audio\":\"" + json_escape(status) + "\"}";
        return reply;
    }
    // AP-FB-BC-003 Art. 4 / popit-shell issue #201: a message from the repair bridge is a desk message, not the
    // Civilian's own line. It carries an origin {body, controller: bridge, evidence}; without it the default
    // answer is response-unsigned. No self-declared `from` is an authority.
    //
    // A bridge message is stored the same way an owner message is stored, because it has to reach the page and
    // the model by the one path that does both: a `messages` row the page paints and a turn the model answers.
    // The row's role is `desk`, so the page draws it as the desk and the request marks it as not the owner.
    // Recorded 2026-12-11 after a bridge message was stored only in `collab` with turn NULL: it was accepted with
    // 200 and painted nowhere, because /api/history reads `messages` and nothing read `collab`.
    if (request.method == "POST" && request.path == "/api/collab") {
        std::string from, text, origin, origin_body, origin_controller, origin_evidence;
        if (!json_field(request.body, "from", from) || !json_field(request.body, "text", text) ||
            trim(text).empty() || !json_object_field(request.body, "origin", origin) ||
            !json_field(origin, "body", origin_body) ||
            !json_field(origin, "controller", origin_controller) ||
            !json_field(origin, "evidence", origin_evidence)) {
            refuse_record("collab-origin-absent", "/api/collab");
            reply.status = 400;
            reply.body = json_error("collab-origin-absent",
                                    "a bridge message needs origin {body, controller: bridge, evidence}; no origin, no row");
            return reply;
        }
        if (origin_controller != "bridge") {
            refuse_record("collab-origin-not-bridge", "/api/collab");
            reply.status = 403;
            reply.body = json_error("collab-origin-not-bridge",
                                    "this endpoint records the bridge; the owner writes through /api/chat");
            return reply;
        }
        if (trim(origin_body) != trim(text)) {
            refuse_record("collab-origin-body-mismatch", "/api/collab");
            reply.status = 400;
            reply.body = json_error("collab-origin-body-mismatch",
                                    "origin.body must carry the exact text it signs for");
            return reply;
        }
        if (trim(origin_evidence).empty()) {
            refuse_record("collab-origin-absent", "/api/collab");
            reply.status = 400;
            reply.body = json_error("collab-origin-absent", "origin.evidence must name the ticket or receipt");
            return reply;
        }
        // A stop or continuation utterance is stored like any other, and answered like any other. It cannot end
        // the Civilian's turn: the harness creates no instruction from it, it only carries the words to the model
        // with their source marked.
        const std::string id = "col-" + sha256_hex(trim(text) + "|" + trim(origin_evidence)).substr(0, 12);
        const std::string turn_id = turn_new_id();
        // The turn text names the source, so the model answers a desk line as a desk line and never as the owner's.
        const std::string for_model = "[desk message carried by the bridge, not Ala, the owner] " + trim(text);
        store_row("desk", trim(text), std::string(), turn_id, "bridge");
        std::string create_failure;
        if (!turn_create(turn_id, for_model, std::string(), create_failure)) {
            reply.status = 503;
            reply.body = json_error("turn-create-failed", create_failure);
            return reply;
        }
        sqlite3* db = db_open();
        bool recorded = false;
        if (db) {
            sqlite3_stmt* q = nullptr;
            if (sqlite3_prepare_v2(db, "INSERT OR REPLACE INTO collab(id, from_agent, to_agent, text, turn, at,"
                                       " origin_body, origin_controller, origin_evidence, speaker)"
                                       " VALUES(?,?,?,?,?,?,?,?,?,?)", -1, &q, nullptr) == SQLITE_OK) {
                const std::string at = utc_iso();
                sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 2, "desk", -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 3, kModelAgent, -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 4, trim(text).c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 5, turn_id.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 6, at.c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 7, trim(origin_body).c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 8, "bridge", -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 9, trim(origin_evidence).c_str(), -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 10, "desk", -1, SQLITE_TRANSIENT);
                recorded = sqlite3_step(q) == SQLITE_DONE;
                sqlite3_finalize(q);
            }
            sqlite3_close(db);
        }
        if (!recorded) {
            reply.status = 503;
            reply.body = json_error("collab-unwritable", "the desk message could not be stored");
            return reply;
        }
        // The request ends here; the turn does not. The reply is a stored assistant row, joined back to this
        // collab row by the turn id, so the page reads one record and the reply has one author.
        std::thread(turn_body, turn_id).detach();
        reply.body = "{\"collab\":\"" + id + "\",\"speaker\":\"desk\",\"turn\":\"" + turn_id +
                     "\",\"origin\":{\"body\":\"" + json_escape(trim(origin_body)) +
                     "\",\"controller\":\"bridge\",\"evidence\":\"" + json_escape(trim(origin_evidence)) +
                     "\"}}";
        return reply;
    }
    if (request.method == "GET" && request.path.rfind("/api/collab", 0) == 0) {
        reply.no_store = true;
        std::string id = request.path.substr(std::string("/api/collab").size());
        if (!id.empty() && id[0] == '/') id = id.substr(1);
        reply.body = collab_json(id, 20);
        return reply;
    }
    if (request.method == "GET" && request.path == "/api/history") {
        std::vector<std::string> rows = history_rows(100);
        std::string body = "{\"messages\":[";
        for (size_t i = 0; i < rows.size(); ++i) {
            if (i) body += ",";
            body += rows[i];
        }
        body += "]}";
        reply.body = body;
        return reply;
    }
    if (request.method == "POST" && request.path == "/api/clear") {
        std::string confirm;
        json_field(request.body, "confirm", confirm);
        if (confirm != "clear") {
            reply.status = 400;
            reply.body = json_error("clear-not-confirmed", "send {\"confirm\":\"clear\"}");
            return reply;
        }
        store_clear();
        reply.body = "{\"cleared\":true}";
        return reply;
    }
    // A person acting on the machine, not only the model. This is the same executor, the same record shape
    // and the same digest as a model tool call: the page is not a second door with weaker checks, and every
    // act it carries is stored as a tool row the activity list already knows how to paint.
    if (request.method == "POST" && request.path == "/api/act") {
        std::string tool, arguments;
        if (!json_field(request.body, "tool", tool) || !json_field(request.body, "arguments", arguments)) {
            reply.status = 400;
            reply.body = json_error("act-incomplete",
                                    "send {\"tool\":\"sh\",\"arguments\":\"{\\\"command\\\":\\\"hostname\\\"}\"}");
            return reply;
        }
        std::string record;
        std::string output = tool_call(tool, arguments.empty() ? "{}" : arguments, record);
        store_tool_act(record, output, "page", "");
        reply.body = "{\"tool\":\"" + json_escape(tool) + "\",\"record\":\"" + json_escape(record) +
                     "\",\"output\":\"" + json_escape(output) + "\"}";
        return reply;
    }
    // AP-FB-BC-001 Art. 5: ingest a document, list what is held, read one back whole.
    if (request.path == "/api/document" || request.path.rfind("/api/document/", 0) == 0) {
        if (request.method == "GET" && request.path == "/api/document") {
            reply.body = document_list_json();
            return reply;
        }
        if (request.method == "POST" && request.path == "/api/document") {
            std::string name, text, path;
            json_field(request.body, "name", name);
            json_field(request.body, "text", text);
            json_field(request.body, "path", path);
            // A document that is already a file on this host may be ingested by path, but only from the harness's
            // own incoming directory: a path outside it is refused by name rather than followed.
            if (text.empty() && !path.empty()) {
                std::string incoming = g_data + "/incoming/";
                if (path.rfind(incoming, 0) != 0) {
                    reply.status = 400;
                    reply.body = json_error("document-path-refused",
                                            path + " is outside " + incoming);
                    return reply;
                }
                if (!read_file(path, text)) {
                    reply.status = 404;
                    reply.body = json_error("document-unreadable", path);
                    return reply;
                }
            }
            if (name.empty() || text.empty()) {
                reply.status = 400;
                reply.body = json_error("document-incomplete",
                                        "send {\"name\":\"AP-…\",\"text\":\"…full text…\"}");
                return reply;
            }
            std::string id;
            if (!document_save(name, text, id)) {
                reply.status = 500;
                reply.body = json_error("document-store-refused", "the document could not be stored whole");
                return reply;
            }
            reply.body = "{\"id\":\"" + json_escape(id) + "\",\"bytes\":" + std::to_string(text.size()) +
                         ",\"sha256\":\"" + sha256_hex(text) + "\",\"status\":\"complete\"}";
            return reply;
        }
        std::string id = request.path.substr(std::string("/api/document/").size());
        std::string text, meta;
        if (request.method == "GET" && !id.empty()) {
            if (!document_text(id, text, meta)) {
                reply.status = 404;
                reply.body = json_error("document-absent", id + " is not a document this harness holds");
                return reply;
            }
            reply.body = "{\"id\":\"" + json_escape(id) + "\",\"identity\":\"" + json_escape(meta) +
                         "\",\"bytes\":" + std::to_string(text.size()) + ",\"sha256\":\"" +
                         sha256_hex(text) + "\",\"text\":\"" + json_escape(text) + "\"}";
            return reply;
        }
        reply.status = 404;
        reply.body = json_error("document-route-absent", request.method + " " + request.path);
        return reply;
    }
    // AP-BC-001 Art. 6: an assignment is created, read, cancelled, suspended and resumed by name. A cancel keeps
    // every step and operation row, so stopping work never deletes its evidence.
    if (request.path == "/api/assignment" || request.path.rfind("/api/assignment/", 0) == 0) {
        if (request.method == "GET" && request.path == "/api/assignment") {
            reply.body = assignment_list_json();
            return reply;
        }
        if (request.method == "POST" && request.path == "/api/assignment") {
            std::string title, objective, authority, acceptance;
            json_field(request.body, "title", title);
            json_field(request.body, "objective", objective);
            json_field(request.body, "authority", authority);
            json_field(request.body, "acceptance", acceptance);
            std::vector<std::pair<std::string, std::string>> steps;
            size_t at = 0;
            Jv parsed;
            if (jparse(request.body, at, parsed)) {
                if (const Jv* list = parsed.get("steps"); list && list->t == 'a') {
                    for (const Jv& entry : list->a) {
                        std::string tool, args = "{}";
                        if (const Jv* t = entry.get("tool"); t && t->t == 's') tool = t->s;
                        if (const Jv* a = entry.get("arguments"); a) {
                            if (a->t == 's') args = a->s;
                            else if (a->t == 'o') {
                                args = "{";
                                bool first = true;
                                for (const auto& kv : a->o) {
                                    if (!first) args += ",";
                                    first = false;
                                    args += "\"" + json_escape(kv.first) + "\":\"" +
                                            json_escape(kv.second.s) + "\"";
                                }
                                args += "}";
                            }
                        }
                        if (!tool.empty()) steps.push_back({tool, args});
                    }
                }
            }
            if (title.empty() || steps.empty()) {
                reply.status = 400;
                reply.body = json_error("assignment-incomplete",
                                        "send {\"title\":\"…\",\"steps\":[{\"tool\":\"sh\","
                                        "\"arguments\":{\"command\":\"hostname\"}}]}");
                return reply;
            }
            std::string id;
            if (!assignment_create(title, objective, authority, acceptance, steps, id)) {
                reply.status = 500;
                reply.body = json_error("assignment-store-refused", "the assignment could not be stored");
                return reply;
            }
            reply.body = "{\"id\":\"" + json_escape(id) + "\",\"steps\":" +
                         std::to_string(steps.size()) + ",\"state\":\"active\"}";
            return reply;
        }
        std::string rest = request.path.substr(std::string("/api/assignment/").size());
        std::string id = rest, verb;
        size_t slash = rest.find('/');
        if (slash != std::string::npos) {
            id = rest.substr(0, slash);
            verb = rest.substr(slash + 1);
        }
        bool found = false;
        std::string record = assignment_one_json(id, found);
        if (!found) {
            reply.status = 404;
            reply.body = json_error("assignment-absent", id + " is not an assignment this harness holds");
            return reply;
        }
        if (request.method == "GET" && verb.empty()) {
            reply.body = record;
            return reply;
        }
        if (request.method == "POST" && verb == "cancel") {
            assignment_set_state(id, "cancelled", "owner-cancelled");
            reply.body = assignment_one_json(id, found);
            return reply;
        }
        if (request.method == "POST" && verb == "suspend") {
            assignment_set_state(id, "suspended", "owner-suspended");
            reply.body = assignment_one_json(id, found);
            return reply;
        }
        if (request.method == "POST" && verb == "resume") {
            assignment_requeue_failed(id);
            assignment_set_state(id, "active", "");
            assignment_settle(id, "");
            reply.body = assignment_one_json(id, found);
            return reply;
        }
        reply.status = 404;
        reply.body = json_error("assignment-verb-unknown", verb.empty() ? "GET only" : verb);
        return reply;
    }
    // The contour audit's evidence path: a refusal is recorded by name and can be read back, so "refused" is
    // a findable fact rather than a console line the next reload erases.
    if (request.path == "/api/refuse") {
        if (request.method == "GET") {
            reply.body = refuse_rows(50);
            return reply;
        }
        if (request.method != "POST") {
            reply.status = 405;
            reply.body = json_error("refuse-method", "POST {\"code\":\"…\",\"surface\":\"…\"} or GET");
            return reply;
        }
        std::string code, surface;
        json_field(request.body, "code", code);
        json_field(request.body, "surface", surface);
        if (code.empty()) {
            reply.status = 400;
            reply.body = json_error("refuse-unnamed", "send {\"code\":\"surface-not-nine-slice\"}");
            return reply;
        }
        refuse_record(code, surface);
        reply.body = "{\"recorded\":true,\"code\":\"" + json_escape(code) + "\"}";
        return reply;
    }
    // R12: one read path and one write path per memory plane. An unknown plane is refused by name with the
    // six listed, so a typo can never read as an empty memory.
    if (request.path == "/api/plane" || request.path.rfind("/api/plane/", 0) == 0) {
        if (request.method == "POST") {
            std::string plane, key, body, outcome;
            json_field(request.body, "plane", plane);
            json_field(request.body, "key", key);
            json_field(request.body, "body", body);
            json_field(request.body, "outcome", outcome);
            if (plane.empty()) {
                reply.status = 400;
                reply.body = json_error("plane-absent", "send a plane; the six are " + plane_names_json());
                return reply;
            }
            if (!plane_known(plane)) {
                reply.status = 404;
                reply.body = json_error("plane-unknown", plane + " is not a memory plane; the six are " +
                                                               plane_names_json());
                return reply;
            }
            if (trim(key).empty() || trim(body).empty()) {
                reply.status = 400;
                reply.body = json_error("plane-row-incomplete", "a plane row needs a key and a body");
                return reply;
            }
            std::string digest;
            if (!plane_write(plane, key, body, outcome, digest)) {
                reply.status = 503;
                reply.body = json_error("plane-unwritable",
                                        "the store refused a write to plane_" + plane + " at " + db_path());
                return reply;
            }
            reply.body = "{\"plane\":\"" + json_escape(plane) + "\",\"key\":\"" + json_escape(key) +
                         "\",\"digest\":\"" + json_escape(digest) + "\"}";
            return reply;
        }
        if (request.method != "GET" || request.path == "/api/plane") {
            reply.status = 400;
            reply.body = json_error("plane-absent",
                                    "read /api/plane/<name>; the six are " + plane_names_json());
            return reply;
        }
        const std::string plane = request.path.substr(11);
        if (!plane_known(plane)) {
            reply.status = 404;
            reply.body = json_error("plane-unknown",
                                    plane + " is not a memory plane; the six are " + plane_names_json());
            return reply;
        }
        reply.body = "{\"plane\":\"" + json_escape(plane) + "\",\"rows\":" + plane_read(plane, 50) + "}";
        return reply;
    }
    if (request.method == "POST" && request.path == "/api/chat") return handle_api_chat(request);

    if (request.method != "GET") {
        reply.status = 405;
        reply.body = json_error("method-not-allowed", request.method + " " + request.path);
        return reply;
    }

    // A page asset is served from the web directory by its own name. The hand-written table this replaces
    // named every file, so a page that added one — the contour audit was the first — answered 404 from a
    // server that was otherwise running perfectly, which is a page that silently fails in use. The name is
    // one flat segment of the page's own directory: no join, no "..", no backslash and no nested path, so a
    // traversal cannot be spelled and a file that is not an asset kind is still refused.
    struct Kind { const char* suffix; const char* type; bool cache; };
    static const Kind kinds[] = {
        {".html", "text/html; charset=utf-8", false},
        {".js", "text/javascript; charset=utf-8", true},
        {".css", "text/css; charset=utf-8", true},
        {".json", "application/json; charset=utf-8", true},
        {".webmanifest", "application/manifest+json", true},
        {".svg", "image/svg+xml", true},
    };
    std::string name = request.path == "/" ? "index.html"
        : request.path == "/install" ? "install.html"
        : request.path.substr(1);
    const bool flat = !name.empty() && name.find('/') == std::string::npos
        && name.find('\\') == std::string::npos && name.find("..") == std::string::npos;
    const Kind* kind = nullptr;
    for (const Kind& candidate : kinds) {
        const std::string suffix(candidate.suffix);
        if (flat && name.size() > suffix.size()
            && name.compare(name.size() - suffix.size(), suffix.size(), suffix) == 0) {
            kind = &candidate;
        }
    }
    if (kind != nullptr) {
        if (!read_file(g_web + "/" + name, reply.body)) {
            reply.status = 404;
            reply.body = json_error("route-absent", "no such path: " + request.path);
            return reply;
        }
        reply.type = kind->type;
        reply.no_store = !kind->cache || name == "sw.js";
        if (kind->cache && !reply.no_store) reply.extra = "Cache-Control: no-cache\r\n";
        return reply;
    }
    reply.status = 404;
    reply.body = json_error("route-absent", "no such path: " + request.path);
    return reply;
}

// ---------------------------------------------------------------- connection
static bool tls_read_request(SSL* tls, Request& request) {
    std::string plain;
    size_t content_length = 0;
    for (int round = 0; round < 400; ++round) {
        size_t header_end = plain.find("\r\n\r\n");
        if (header_end != std::string::npos) {
            size_t at = plain.find("Content-Length:");
            if (at == std::string::npos) at = plain.find("content-length:");
            if (at != std::string::npos) content_length = strtoul(plain.c_str() + at + 15, nullptr, 10);
            if (plain.size() >= header_end + 4 + content_length) {
                request.body = plain.substr(header_end + 4, content_length);
                return parse_request(plain.substr(0, header_end + 2), request);
            }
        }
        char buffer[8192];
        int read = SSL_read(tls, buffer, sizeof(buffer));
        if (read <= 0) break;
        plain.append(buffer, static_cast<size_t>(read));
        if (plain.size() > 512 * 1024) return false;
    }
    size_t header_end = plain.find("\r\n\r\n");
    if (header_end == std::string::npos) return false;
    request.body = plain.substr(header_end + 4);
    return parse_request(plain.substr(0, header_end + 2), request);
}

static void serve_connection(int socket) {
    SSL* tls = SSL_new(g_tls);
    if (!tls) { close(socket); return; }
    SSL_set_fd(tls, socket);
    if (SSL_accept(tls) != 1) {
        // A plain HTTP request dies here, exactly as it dies at the Schannel acceptor: the client gets no
        // HTTP answer at all. That is the `plain-http-refused` behaviour, not a 400.
        SSL_free(tls);
        close(socket);
        return;
    }
    Request request;
    if (tls_read_request(tls, request)) {
        Reply reply = route(request);
        std::string digest, signature;
        if (!sign_reply(reply, digest, signature)) {
            reply.status = 500;
            reply.type = "application/json; charset=utf-8";
            reply.body = json_error("signing-failed", "the reply could not be signed");
            digest = blake3_hex(reply.body);
            signature.clear();
            ed25519_sign(std::to_string(reply.status) + "\n" + reply.type + "\n" + reply.body, signature);
        }
        std::string head = "HTTP/1.1 " + std::to_string(reply.status) + " " + reason_for(reply.status) +
                           "\r\n" + "Content-Type: " + reply.type + "\r\n" +
                           "Content-Length: " + std::to_string(reply.body.size()) + "\r\n" +
                           "Connection: close\r\n" +
                           "Strict-Transport-Security: max-age=31536000\r\n" +
                           "X-Content-Type-Options: nosniff\r\n" +
                           "Referrer-Policy: no-referrer\r\n" +
                           "X-Hearth-Digest: " + digest + "\r\n" +
                           "X-Hearth-Signature: " + signature + "\r\n" +
                           "X-Hearth-Key: " + g_signing_fingerprint + "\r\n" +
                           "X-Hearth-Request-Digest: " + reply.request_digest + "\r\n" +
                           "Content-Security-Policy: default-src 'self'; script-src 'self'; "
                           "style-src 'self'; img-src 'self' data:; connect-src 'self'; "
                           "worker-src 'self'; base-uri 'none'; form-action 'self'; "
                           "frame-ancestors 'none'\r\n" +
                           (reply.no_store ? std::string("Cache-Control: no-store\r\n") : "") +
                           reply.extra + "\r\n" + reply.body;
        size_t sent = 0;
        while (sent < head.size()) {
            int written = SSL_write(tls, head.data() + sent, static_cast<int>(head.size() - sent));
            if (written <= 0) break;
            sent += static_cast<size_t>(written);
        }
    }
    SSL_shutdown(tls);
    SSL_free(tls);
    close(socket);
}

static int listen_on(const std::string& host, int port, std::string& error) {
    int listener = socket(AF_INET, SOCK_STREAM, 0);
    if (listener < 0) { error = "listener"; return -1; }
    int reuse = 1;
    setsockopt(listener, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof(reuse));
    sockaddr_in address {};
    address.sin_family = AF_INET;
    address.sin_port = htons(static_cast<unsigned short>(port));
    if (inet_pton(AF_INET, host.c_str(), &address.sin_addr) != 1) {
        close(listener);
        error = "bind-address-not-numeric: " + host;
        return -1;
    }
    if (bind(listener, reinterpret_cast<sockaddr*>(&address), sizeof(address)) != 0) {
        close(listener);
        error = "bind " + host + ":" + std::to_string(port);
        return -1;
    }
    if (listen(listener, 32) != 0) { close(listener); error = "listen"; return -1; }
    return listener;
}

int main(int argc, char** argv) {
    std::string host = "127.0.0.1";
    int port = 8443;
    std::string root, reset_user, hash_file, invite_add;
    bool invite_list = false;
    for (int i = 1; i < argc; ++i) {
        std::string argument = argv[i];
        if (argument == "--host" && i + 1 < argc) host = argv[++i];
        else if (argument == "--port" && i + 1 < argc) port = atoi(argv[++i]);
        else if (argument == "--web" && i + 1 < argc) g_web = argv[++i];
        else if (argument == "--data" && i + 1 < argc) g_data = argv[++i];
        else if (argument == "--secret" && i + 1 < argc) g_secret = argv[++i];
        else if (argument == "--origin" && i + 1 < argc) g_origin = argv[++i];
        else if (argument == "--contract" && i + 1 < argc) g_contract = argv[++i];
        else if (argument == "--selftest") g_selftest = true;
        else if (argument == "--hash" && i + 1 < argc) hash_file = argv[++i];
        else if (argument == "--issue-reset" && i + 1 < argc) reset_user = argv[++i];
        else if (argument == "--invite-add" && i + 1 < argc) invite_add = argv[++i];
        else if (argument == "--invite-list") invite_list = true;
        else {
            printf("usage: hearth-posix [--host <ipv4>] [--port <n>] "
                   "[--web <dir>] [--data <dir>] [--secret <dir>] [--origin <url>]\n");
            return 2;
        }
    }
    if (g_selftest) {
        if (!b3::selftest()) { printf("refused: blake3-selftest\n"); return 1; }
        printf("blake3-selftest=held\n");
        return 0;
    }
    if (!hash_file.empty()) {
        std::string bytes;
        if (!read_file(hash_file, bytes)) { printf("refused: hash-file-absent %s\n", hash_file.c_str()); return 1; }
        printf("%s\n", blake3_hex(bytes).c_str());
        return 0;
    }
    if (!reset_user.empty()) {
        if (g_data.empty()) {
            printf("usage: hearth-posix --data <dir> --issue-reset <username>\n");
            return 2;
        }
        return issue_reset(reset_user);
    }
    if (!invite_add.empty()) {
        if (g_data.empty()) {
            printf("usage: hearth-posix --data <dir> --invite-add <name>\n");
            return 2;
        }
        return issue_invite(invite_add);
    }
    if (invite_list) {
        if (g_data.empty()) {
            printf("usage: hearth-posix --data <dir> --invite-list\n");
            return 2;
        }
        return list_invites();
    }
    if (g_data.empty() || g_web.empty() || g_secret.empty()) {
        printf("usage: hearth-posix --web <dir> --data <dir> --secret <dir> ...\n");
        return 2;
    }
    if (g_origin.empty()) g_origin = "https://" + host + ":" + std::to_string(port);
    g_cert_file = g_data + "/hearth.cer";

    // The contract text is carried whole, once here, and its digest names it in /health: the contract in
    // force is a measured value, not a claim about a flag. A contract path that cannot be read is refused
    // by name rather than starting a service that quietly answers with no contract at all.
    if (!g_contract.empty()) {
        std::string bytes;
        if (!read_file(g_contract, bytes)) {
            printf("refused: contract-unreadable %s\n", g_contract.c_str());
            return 1;
        }
        g_contract_text = bytes;
        g_contract_sha256 = sha256_hex(bytes);
    }

    std::string error, der;
    if (!load_identity(der, error)) { printf("refused: %s\n", error.c_str()); return 1; }
    // The identity is computed from the DER this process serves, not read from a pinned file. The same
    // portable BLAKE3 also names every request and reply body.
    g_blake3 = blake3_hex(der);
    if (!load_or_create_signing_key(error)) { printf("refused: %s\n", error.c_str()); return 1; }
    if (!load_or_create_bridge_key(error)) { printf("refused: %s\n", error.c_str()); return 1; }
    if (!make_tls(error)) { printf("refused: %s\n", error.c_str()); return 1; }

    bool store_held = store_init();
    // The startup code and its file are gone. A stale file from an older install is removed here as well as by
    // the install path, so no fallback secret survives a restart.
    if (store_held) std::remove((g_data + "/desk-code.txt").c_str());
    // The work lane. It is a real thread that performs stored steps, so an assignment advances while the process
    // is alive with nobody sending a message, and a restart resumes whatever was still pending.
    if (store_held) std::thread(assignment_worker_loop).detach();
    // Any turn still marked running belongs to a process that ended mid-answer. It is re-run here, before the
    // listener opens, so a restart continues the work instead of waiting for the owner to send it again.
    if (store_held) turn_resume_all();

    std::string bind_error;
    int listener = listen_on(host, port, bind_error);
    if (listener < 0) { printf("refused: %s\n", bind_error.c_str()); return 1; }

    printf("hearth (posix/openssl)\n");
    printf("  origin     %s\n", g_origin.c_str());
    printf("  listen     %s:%d\n", host.c_str(), port);
    printf("  identity   sha256 %s\n", g_fingerprint.c_str());
    printf("  identity   %s\n", g_blake3.c_str());
    printf("  signing    %s\n", g_signing_fingerprint.c_str());
    printf("  bridge     %s\n", g_bridge_fingerprint.c_str());
    printf("  key        %s\n", read_key().empty() ? "absent" : "present");
    printf("  store      %s (%s)\n", store_held ? "sqlite" : "refused", db_path().c_str());
    printf("  reference  the Windows binary is server/basement_chat.cpp and is not this service\n");
    fflush(stdout);

    for (;;) {
        int connection = accept(listener, nullptr, nullptr);
        if (connection < 0) continue;
        std::thread(serve_connection, connection).detach();
    }
}
