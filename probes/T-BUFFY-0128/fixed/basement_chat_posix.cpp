// basement-chat on the family's Debian side: the same surface as the Windows reference
// (server/basement_chat.cpp), carried by the stack that host already uses.
//
// What is the same, deliberately, byte for byte: every route, every refusal code, every refusal message,
// the history file's row shape, the upstream request body, the response headers (HSTS, nosniff,
// Referrer-Policy, the CSP that forbids third-party script) and the certificate identity. The certificate
// and its key are the files the Windows server exported (data/basement-chat-cert.pem, data/basement-chat-key.pem),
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
#include <condition_variable>
#include <mutex>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#include <thread>

static const char* kName = "basement-chat";
static const char* kIdentitySchema = "basement-chat.identity/1";
static const char* kModel = "deepseek/deepseek-v4.1-flash-1214-free";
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
// A stream listener does not sleep and re-read the store. Anything that changes what a reader would see says so
// once, here, and every open stream wakes and reads it: the live text when a delta lands, the stored rows when a
// turn or an event is written. The mutex is also the guard the frames are built under, so a frame cannot be cut
// across two appends.
static std::condition_variable g_live_cv;
static unsigned long long g_live_wake = 0;

static void live_begin() {
    std::lock_guard<std::mutex> held(g_live_mutex);
    g_live_text.clear();
    g_live_open = true;
    ++g_live_seq;
    ++g_live_wake;
    g_live_cv.notify_all();
}

static void live_append(const std::string& delta) {
    if (delta.empty()) return;
    std::lock_guard<std::mutex> held(g_live_mutex);
    if (g_live_text.size() < 200000) g_live_text += delta;
    ++g_live_seq;
    ++g_live_wake;
    g_live_cv.notify_all();
}

static void live_end() {
    std::lock_guard<std::mutex> held(g_live_mutex);
    g_live_open = false;
    ++g_live_seq;
    ++g_live_wake;
    g_live_cv.notify_all();
}

// A stream carries the same rows the page used to poll, so the writer that stores a row is the writer that wakes
// the readers. Called without g_live_mutex held, from the store paths, after the row is committed.
static void live_wake_readers() {
    {
        std::lock_guard<std::mutex> held(g_live_mutex);
        ++g_live_wake;
    }
    g_live_cv.notify_all();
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
    return load_or_create_key(g_data + "/basement-chat-signing-key.pem",
                              g_data + "/basement-chat-signing-public.pem",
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
    if (!read_file(g_data + "/basement-chat-cert.pem", pem)) {
        error = "certificate-file-absent: " + g_data + "/basement-chat-cert.pem";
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
    if (SSL_CTX_use_certificate_chain_file(g_tls, (g_data + "/basement-chat-cert.pem").c_str()) != 1) {
        error = "tls-certificate";
        return false;
    }
    if (SSL_CTX_use_PrivateKey_file(g_tls, (g_data + "/basement-chat-key.pem").c_str(), SSL_FILETYPE_PEM) != 1) {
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

// The port this process listens on, set once in main. The standing routines are stored as command strings, so a
// routine that reads this harness's health or its own store must name the same port and the same store this
// process is actually serving. A hardcoded 8443 and a hardcoded data path made a scratch boot read the live
// office and report on a store it was not running from (measured on a scratch turn, 2026-12-16).
static int g_listen_port = 8443;

// Every reader and writer in this process opens its own short-lived connection, and the store arrived in
// SQLite's default rollback-journal mode. In that mode a writer takes an exclusive lock for the whole commit,
// so a reader that arrives in the same moment is refused: measured on this store 2026-12-17, a plain
// `select count(*) from sqlite_master` answered `database is locked (5)` while nothing was wrong with the file,
// and `collab`'s schema read as "no such table" for the same reason. Under load that becomes lost rows: the
// nonce insert and the collab insert are separate statements on separate connections, and the one that meets
// the lock reports a refusal that never happened.
//
// The fix is the mode, not a retry: WAL lets readers read while a writer commits, which is the shape this
// process actually has (many readers, several writers, one file). The conversion is done once per process and
// its result is read back from SQLite's own answer rather than assumed; a connection that cannot convert keeps
// working in the old mode instead of failing. `synchronous` keeps its default (FULL), because a stored turn is
// the office's durable record and this change is about contention, not about trading durability for speed.
static std::atomic<bool> g_store_wal{false};

// A WAL that is never checkpointed grows without bound. Measured on this store 2026-12-17: 38,126,512 bytes of
// `chat.db-wal` against a 25,350,144-byte `chat.db`, and `PRAGMA wal_checkpoint(TRUNCATE)` then reclaimed it to 32
// bytes with `quick_check` still `ok`. The mode conversion below is not enough on its own: SQLite's automatic
// checkpoint runs at a commit on one connection and gives up silently when another connection holds a read
// snapshot, and this process opens a short-lived connection per read — so under the load this office actually
// carries, the automatic pass rarely gets its window. The bound is therefore made explicit here, at most once
// every five minutes, and the result is a value read back from the store rather than a claim. A TRUNCATE that
// meets a reader is a no-op with a busy return; it costs one poll and never blocks a turn.
static std::atomic<long long> g_last_checkpoint{0};
static const long long kCheckpointSeconds = 300;

static sqlite3* db_open() {
    sqlite3* db = nullptr;
    if (sqlite3_open(db_path().c_str(), &db) != SQLITE_OK) {
        if (db) sqlite3_close(db);
        return nullptr;
    }
    // 15 s: longer than every write this process makes, so an ordinary commit is waited out instead of being
    // reported as a busy store. It is a ceiling for a real jam, not the ordinary path.
    sqlite3_busy_timeout(db, 15000);
    if (!g_store_wal.load()) {
        sqlite3_stmt* q = nullptr;
        bool converted = false;
        if (sqlite3_prepare_v2(db, "PRAGMA journal_mode=WAL", -1, &q, nullptr) == SQLITE_OK) {
            if (sqlite3_step(q) == SQLITE_ROW) {
                const unsigned char* mode = sqlite3_column_text(q, 0);
                converted = mode && sqlite3_stricmp(reinterpret_cast<const char*>(mode), "wal") == 0;
            }
            sqlite3_finalize(q);
        }
        // A conversion that did not happen leaves the flag clear, so the next connection asks again; the store
        // is never assumed to be in a mode it was not observed in.
        if (converted) g_store_wal.store(true);
    }
    return db;
}

// The bound is applied here, on the cadence thread, and never on a request thread: a turn that is answering is
// not made to wait behind housekeeping. The reading afterwards is the store's own `wal_checkpoint` triple
// (busy, log, checkpointed), recorded on stderr so a checkpoint that never completes names itself instead of
// being invisible. See `g_last_checkpoint` for why the automatic pass could not be relied on.
static void store_checkpoint_if_due() {
    if (!g_store_wal.load()) return;
    const long long now = static_cast<long long>(time(nullptr));
    const long long last = g_last_checkpoint.load();
    if (last != 0 && now - last < kCheckpointSeconds) return;
    g_last_checkpoint.store(now);
    sqlite3* db = nullptr;
    if (sqlite3_open(db_path().c_str(), &db) != SQLITE_OK) {
        if (db) sqlite3_close(db);
        return;
    }
    sqlite3_busy_timeout(db, 5000);
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "PRAGMA wal_checkpoint(TRUNCATE)", -1, &q, nullptr) == SQLITE_OK) {
        if (sqlite3_step(q) == SQLITE_ROW) {
            const int busy = sqlite3_column_int(q, 0);
            const int log = sqlite3_column_int(q, 1);
            const int done = sqlite3_column_int(q, 2);
            if (busy != 0) {
                std::fprintf(stderr, "checkpoint: busy=%d log=%d checkpointed=%d (a reader held the WAL)\n",
                             busy, log, done);
            }
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}


// The acceptance contract (secure_shell_v2 SECURE-SHELL-V2-CUA-CIVILIAN-ACCEPTANCE.md §2) requires a stable
// AgentId on every action record and an artifact digest per event. A message is this assistant's event, so the
// row carries both: the identity outlives the process, and the digest is what an auditor recomputes.
static const char* kSchema =
    "CREATE TABLE IF NOT EXISTS identity (agent_id TEXT PRIMARY KEY, created_at TEXT NOT NULL,"
    "origin TEXT, model TEXT);"
    "CREATE TABLE IF NOT EXISTS messages ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, role TEXT NOT NULL,"
    "content TEXT NOT NULL, model TEXT, request_id TEXT, agent_id TEXT, digest TEXT, origin TEXT,"
    " account_id INTEGER NOT NULL DEFAULT 0);"
    "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);";

// The agent id is derived from the certificate this service already serves, so it is one identity across
// restarts, model changes and store rebuilds rather than a name invented per run.
static std::string agent_id() {
    std::string id = "basement-chat:";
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
                      const std::string& request_id, const std::string& explicit_origin = std::string(),
                      long long account_id = 0);

// Declared here because the document store is written before the shell runner and the column reader, and this
// file keeps one implementation of each rather than a local copy to dodge the ordering.
// `seconds <= 0` means no `timeout` wrapper: the command runs until it finishes on its own. The owner retired
// the 60-second cap on 2026-12-14 because a shell act that is still working (an rsync over a failing drive, a
// build, a sweep) was being killed mid-way and reported as a failure of the command rather than of the cap.
// The paths that must stay bounded (the deploy build and its swap) pass their own seconds explicitly.
static std::string sh_run(const std::string& command, int& code, int seconds = 0);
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

// A row whose steps nobody settled. `assignment_settle` computes the state from the steps, and every ordinary
// path reaches it — but the settle is one more write on a store that other threads are also writing, and the
// insert of the op row and the update of the step are separate statements on separate connections. When they meet
// a busy store the evidence is dropped and the assignment is left exactly as it was: `active`, with no pending
// step and no op row. That is not the state its steps imply, and the routine in-flight guard trusts the row — so
// nothing can ever see it finish.
//
// Measured on the live office store 2026-12-17: `asg-b71e4fdcc67d` (`routine:civilian-reading`) carried its
// refusal reason `sh exit 5` while still reading `active`, its single step read `failed`, and it had no
// assignment_ops row at all. `civilian-reading` therefore deferred on every cadence: 100 minutes past due with
// its fire count frozen at 15, while the three sibling routines kept firing. The probe that measured it is
// probes/2026-12-17-assignment-left-active-with-a-reason.sh.
//
// This recomputes the state with the same rule `assignment_settle` uses, and writes the correction where refusals
// are read, so a lost settle is an observation rather than a tidy-up nobody can see. It runs at store open,
// before the cadence thread starts, on the connection store_init already holds.
static void assignment_reconcile_lost_settles(sqlite3* db) {
    std::vector<std::pair<std::string, std::string>> stuck;  // (id, title)
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT a.id, a.title FROM assignments a WHERE a.state = 'active'"
                               " AND NOT EXISTS(SELECT 1 FROM assignment_steps s WHERE s.assignment_id = a.id"
                               " AND s.state = 'pending')",
                           -1, &q, nullptr) != SQLITE_OK) {
        return;
    }
    while (sqlite3_step(q) == SQLITE_ROW) stuck.push_back({column_text(q, 0), column_text(q, 1)});
    sqlite3_finalize(q);
    if (stuck.empty()) return;
    const std::string at = utc_iso();
    for (const auto& row : stuck) {
        long long failed = 0;
        if (sqlite3_prepare_v2(db, "SELECT COUNT(*) FROM assignment_steps WHERE assignment_id = ?"
                                   " AND state = 'failed'", -1, &q, nullptr) == SQLITE_OK) {
            sqlite3_bind_text(q, 1, row.first.c_str(), -1, SQLITE_TRANSIENT);
            if (sqlite3_step(q) == SQLITE_ROW) failed = sqlite3_column_int64(q, 0);
            sqlite3_finalize(q);
        }
        // Same rule as assignment_settle: a failed step blocks, an empty queue completes, nothing is asserted.
        const char* state = failed > 0 ? "blocked" : "completed";
        sqlite3_stmt* u = nullptr;
        if (sqlite3_prepare_v2(db, "UPDATE assignments SET state = ?, updated_at = ? WHERE id = ?", -1, &u,
                               nullptr) == SQLITE_OK) {
            sqlite3_bind_text(u, 1, state, -1, SQLITE_STATIC);
            sqlite3_bind_text(u, 2, at.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_text(u, 3, row.first.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_step(u);
            sqlite3_finalize(u);
        }
        sqlite3_stmt* r = nullptr;
        if (sqlite3_prepare_v2(db, "INSERT INTO refusals(at, code, surface) VALUES(?,?,?)", -1, &r, nullptr) ==
            SQLITE_OK) {
            const std::string surface = "store/open " + row.first + " " + row.second + " -> " + state;
            sqlite3_bind_text(r, 1, at.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_text(r, 2, "assignment-settled-late", -1, SQLITE_STATIC);
            sqlite3_bind_text(r, 3, surface.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_step(r);
            sqlite3_finalize(r);
        }
    }
}

// How an assignment is stored. `state` is the row's first state; the POST handler can create one that is offered
// but not yet runnable ("suspended"), which is how work reaches the civilian instead of the worker draining it
// before a tick can see it. The steps are written the same way in either case, so resuming is the whole
// difference between offered and executed.
static bool assignment_create_in(const std::string& title, const std::string& objective,
                                 const std::string& authority, const std::string& acceptance,
                                 const std::vector<std::pair<std::string, std::string>>& steps,
                                 const std::string& state, std::string& id_out) {
    sqlite3* db = db_open();
    if (!db) return false;
    std::string id = assignment_new_id(title), at = utc_iso();
    bool ok = false;
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "INSERT INTO assignments(id, title, objective, authority, acceptance, state,"
                               " created_at, updated_at) VALUES(?,?,?,?,?,?,?,?)",
                           -1, &stmt, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(stmt, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 2, title.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 3, objective.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 4, authority.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 5, acceptance.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 6, state.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 7, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(stmt, 8, at.c_str(), -1, SQLITE_TRANSIENT);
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

// Every existing caller means an immediately runnable assignment.
static bool assignment_create(const std::string& title, const std::string& objective,
                              const std::string& authority, const std::string& acceptance,
                              const std::vector<std::pair<std::string, std::string>>& steps,
                              std::string& id_out) {
    return assignment_create_in(title, objective, authority, acceptance, steps, "active", id_out);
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

static std::string assignment_runtime_json(sqlite3* db) {
    std::string body = "{\"worker\":\"" + std::string(g_worker_running.load() ? "running" : "stopped") +
                       "\",\"ticks\":" + std::to_string(g_worker_ticks.load()) +
                       ",\"ops_done\":" + std::to_string(g_worker_ops.load());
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

// An older store's accounts table was created when this schema still said role TEXT NOT NULL DEFAULT 'owner'.
// CREATE TABLE IF NOT EXISTS never rewrites a table that exists, so that store kept the old default while a
// fresh store got DEFAULT 'member'. Nothing inserts a row without naming role (handle_signup_form binds
// kSignupRole), so the old default was never reached; the rebuild only removes it, so the schema an older
// store carries is the one the CREATE above gives a fresh store. Rows are copied verbatim, ids included. It
// runs only while the old default text is present; a store already carrying DEFAULT 'member' is not touched.
static void fix_accounts_role_default(sqlite3* db) {
    sqlite3_stmt* q = nullptr;
    bool old_default = false;
    if (sqlite3_prepare_v2(db, "SELECT sql FROM sqlite_master WHERE type='table' AND name='accounts'", -1, &q, nullptr) == SQLITE_OK) {
        if (sqlite3_step(q) == SQLITE_ROW) {
            const unsigned char* sql = sqlite3_column_text(q, 0);
            old_default = sql && std::string(reinterpret_cast<const char*>(sql)).find("DEFAULT 'owner'") != std::string::npos;
        }
        sqlite3_finalize(q);
    }
    if (!old_default) return;
    if (!exec(db, "BEGIN IMMEDIATE")) return;
    const char* const kRebuild =
        "DROP TABLE IF EXISTS accounts_rebuilt;"
        "CREATE TABLE accounts_rebuilt(id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " username TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,"
        " role TEXT NOT NULL DEFAULT 'member', status TEXT NOT NULL DEFAULT 'active',"
        " failed_attempts INTEGER NOT NULL DEFAULT 0, locked_until TEXT NOT NULL DEFAULT '',"
        " created_at TEXT NOT NULL, last_login_at TEXT NOT NULL DEFAULT '',"
        " signing_key TEXT NOT NULL DEFAULT '');"
        "INSERT INTO accounts_rebuilt(id, username, password_hash, role, status, failed_attempts, locked_until, created_at, last_login_at, signing_key)"
        " SELECT id, username, password_hash, role, status, failed_attempts, locked_until, created_at, last_login_at, signing_key FROM accounts;"
        "DROP TABLE accounts;"
        "ALTER TABLE accounts_rebuilt RENAME TO accounts;";
    if (!exec(db, kRebuild) || !exec(db, "COMMIT")) {
        std::fprintf(stderr, "store: accounts role-default rebuild refused; the old table is kept as it was\n");
        exec(db, "ROLLBACK");
        return;
    }
    std::fprintf(stderr, "store: accounts role default rebuilt from 'owner' to 'member' (rows kept)\n");
}

static bool store_init() {
    sqlite3* db = db_open();
    if (!db) {
        std::fprintf(stderr, "store: cannot open %s\n", db_path().c_str());
        return false;
    }
    bool held = exec(db, kSchema);
    if (held) {
        // The name trail is created first because the backfill below reads it: the store's other CREATE
        // statements run in one later exec, after the backfill, so a table defined only there would be absent
        // on the very boot that needs to seed and read it.
        exec(db, "CREATE TABLE IF NOT EXISTS account_names(account_id INTEGER NOT NULL,"
                 " name TEXT NOT NULL COLLATE NOCASE,"
                 " first_at TEXT NOT NULL, last_at TEXT NOT NULL, PRIMARY KEY(account_id, name))");
        // An older store predates these two columns; adding them keeps its rows.
        exec(db, "ALTER TABLE messages ADD COLUMN agent_id TEXT");
        exec(db, "ALTER TABLE messages ADD COLUMN digest TEXT");
        // FBDH-001: a stored row has an origin. A user row is owner-origin. A row that carries the client stop
        // line is harness-origin and is kept as history but never replayed into a model request. The text is not
        // rewritten; only its origin is recorded.
        exec(db, "ALTER TABLE messages ADD COLUMN origin TEXT");
        // The account that posted a row, so a rename does not orphan it. The stored origin stays as the
        // fallback for rows with no account (owner, routine:*, desk and bridge); history_rows resolves the
        // live username from accounts at read time when the id is present.
        exec(db, "ALTER TABLE messages ADD COLUMN account_id INTEGER NOT NULL DEFAULT 0");
        ensure_identity(db);
        // The legacy import runs before the origin update, so every imported row is classified too.
        import_legacy_log(db);
        exec(db, "UPDATE messages SET origin = CASE WHEN role='user' THEN 'owner' ELSE role END"
                 " WHERE origin IS NULL");
        // A user row is never harness-origin: an owner instruction that says "do not continue" stays an
        // owner instruction. Only a non-user row that carries the client stop wording is kept out of replay.
        exec(db, "UPDATE messages SET origin='harness' WHERE role <> 'user' AND (content LIKE"
                 " '%stopped the previous response%' OR content LIKE '%do not continue%')");
        // The name trail: every caller a desk session was opened for, plus every account's current name.
        // A rename is done by a direct UPDATE of accounts.username (the operator's path), which leaves no
        // record of the old name on the account row; the session rows do keep the caller each sign-in used,
        // so they are the account's own witness to the names it has answered to.
        exec(db, "INSERT OR IGNORE INTO account_names(account_id, name, first_at, last_at)"
                 " SELECT s.account_id, s.caller, MIN(s.created_at), MAX(s.created_at) FROM desk_sessions s"
                 " WHERE s.account_id > 0 AND TRIM(s.caller) <> '' GROUP BY s.account_id, s.caller");
        exec(db, "INSERT OR IGNORE INTO account_names(account_id, name, first_at, last_at)"
                 " SELECT a.id, a.username, a.created_at, a.created_at FROM accounts a");
        // One-time backfill for rows posted before the account id was stored: a user row whose frozen origin
        // matches a non-owner account's current username belongs to that account. The origin match is exact and
        // only fills account_id = 0, so a later rename cannot re-attribute a row and already-bound rows keep
        // their id. The labels the desk draws itself are reserved and never bound by an account name, even if
        // an operator ever gave a non-owner account that name: 'owner' (the owner bubble), 'desk', 'bridge' and
        // 'harness'. Measured: a partner account renamed to 'owner' used to pull every owner row into it on
        // boot (probes/2026-12-22-rename-survival, reserved_label_never_bound).
        exec(db, "UPDATE messages SET account_id = (SELECT a.id FROM accounts a WHERE a.username = messages.origin"
                 " AND a.role <> 'owner') WHERE role='user' AND account_id = 0 AND origin IS NOT NULL"
                 " AND origin <> '' AND lower(origin) NOT IN ('owner','desk','bridge','harness')"
                 " AND EXISTS (SELECT 1 FROM accounts a WHERE a.username = messages.origin"
                 " AND a.role <> 'owner')");
        // A row posted under a name the account no longer carries (before a rename, or relabelled by an operator
        // patch) is bound by the name trail, not by the string alone: the origin must be a name this non-owner
        // account actually used (account_names, seeded from its own sessions), that name must belong to exactly
        // one non-owner account, and no account may hold it as its current username now (so a name someone else
        // took over later cannot pull their rows into the old account). See probes/2026-12-22-rename-survival.
        exec(db, "UPDATE messages SET account_id = (SELECT h.account_id FROM account_names h"
                 " JOIN accounts a ON a.id = h.account_id AND a.role <> 'owner'"
                 " WHERE h.name = messages.origin LIMIT 1)"
                 " WHERE role='user' AND account_id = 0 AND origin IS NOT NULL AND origin <> ''"
                 " AND lower(origin) NOT IN ('owner','desk','bridge','harness')"
                 " AND NOT EXISTS (SELECT 1 FROM accounts a WHERE a.username = messages.origin)"
                 " AND EXISTS (SELECT 1 FROM account_names h JOIN accounts a ON a.id = h.account_id"
                 " AND a.role <> 'owner' WHERE h.name = messages.origin GROUP BY h.name"
                 " HAVING COUNT(DISTINCT h.account_id) = 1)");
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
             // A routine is the harness's own recurring intention: a name, a cadence, and the steps it means.
             // It is durable state like an assignment, so a restart finds the same routines and the same next
             // occurrence instead of rebuilding them from a transcript.
             "CREATE TABLE IF NOT EXISTS routines(id INTEGER PRIMARY KEY AUTOINCREMENT,"
             " name TEXT NOT NULL UNIQUE, interval_seconds INTEGER NOT NULL, next_at INTEGER NOT NULL,"
             " state TEXT NOT NULL, steps TEXT NOT NULL, objective TEXT, created_at TEXT NOT NULL,"
             " last_at TEXT, fires INTEGER NOT NULL DEFAULT 0);"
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
             " role TEXT NOT NULL DEFAULT 'member', status TEXT NOT NULL DEFAULT 'active',"
             " failed_attempts INTEGER NOT NULL DEFAULT 0, locked_until TEXT NOT NULL DEFAULT '',"
             " created_at TEXT NOT NULL, last_login_at TEXT NOT NULL DEFAULT '',"
             " signing_key TEXT NOT NULL DEFAULT '');"
             "CREATE TABLE IF NOT EXISTS reset_tokens(token_hash TEXT PRIMARY KEY, account_id INTEGER NOT NULL,"
             " created_at TEXT NOT NULL, expires_at TEXT NOT NULL, used_at TEXT NOT NULL DEFAULT '');"
             // The names an account has had. The accounts row carries only the current username, so a rename
             // done by a direct UPDATE (the operator's own path) would lose the old name; a desk session
             // records the caller it was made for, and each sign-in adds the name in use. The trail is the
             // witness a backfill reads: it binds an older row by the name the account actually used, not by
             // whatever string happens to sit in the origin column.
             "CREATE TABLE IF NOT EXISTS account_names(account_id INTEGER NOT NULL,"
             " name TEXT NOT NULL COLLATE NOCASE,"
             " first_at TEXT NOT NULL, last_at TEXT NOT NULL, PRIMARY KEY(account_id, name));"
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
        // Work carries the module's own priority (cua_civilian._work_candidate: utility = 100 + priority*50
        // + skillFit*30 + ownership*10 - distance*2), ranked by (-score, id) in choose(). This host has a
        // queue, not a site graph, so the part it can honestly carry is the declared priority; the rest of
        // the utility is not invented here. A row from before the column reads 0 and ranks by id as before.
        exec(db, "ALTER TABLE assignments ADD COLUMN priority INTEGER NOT NULL DEFAULT 0");
        exec(db, "ALTER TABLE desk_sessions ADD COLUMN account_id INTEGER NOT NULL DEFAULT 0");
        // One signing key per account, stored as base64 SPKI in accounts.signing_key. The old per-session
        // column is removed; it was a second copy of the same fact and no live route reads it.
        exec(db, "ALTER TABLE accounts ADD COLUMN signing_key TEXT NOT NULL DEFAULT ''");
        exec(db, "ALTER TABLE desk_sessions DROP COLUMN public_key");
        // A nonce is spent once. The row is the replay check, not a timestamp the client can choose.
        exec(db, "CREATE TABLE IF NOT EXISTS request_nonces(nonce TEXT PRIMARY KEY, at TEXT NOT NULL)");
        // The thread a history row belongs to is resolved at read time: a tool row's call id maps to its turn
        // through `events.call_id`, a final answer's text maps to the turn that stored the same reply. Without
        // these two indexes each row scanned the whole events/turns table (measured 2.2 s for 140 rows);
        // with them the same read is a handful of index lookups. They are created here so an older store
        // gets them on the next boot.
        exec(db, "CREATE INDEX IF NOT EXISTS idx_events_call_id ON events(call_id)");
        exec(db, "CREATE INDEX IF NOT EXISTS idx_turns_reply ON turns(reply)");
        // An older store's accounts table was created when the schema still said DEFAULT 'owner' on role, and
        // CREATE TABLE IF NOT EXISTS never rewrites a table that already exists. Every insert names its role
        // explicitly (handle_signup_form binds kSignupRole), so the old default granted nothing; it is rebuilt
        // here so the schema an older store keeps is the one the CREATE above gives a fresh store. Rows are
        // copied verbatim, ids included; a store already carrying DEFAULT 'member' is left untouched.
        fix_accounts_role_default(db);
        // Last, once every table it reads exists: a row whose settle was lost is put back into the state its own
        // steps imply, and the correction is recorded as `assignment-settled-late`. See the function's note.
        assignment_reconcile_lost_settles(db);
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
    // Remember the name this account signed in under; a later rename leaves the old name in the trail so
    // rows posted before the rename can be bound to the account that actually wrote them.
    if (held && sqlite3_prepare_v2(db, "INSERT INTO account_names(account_id, name, first_at, last_at)"
                                       " VALUES(?,?,?,?) ON CONFLICT(account_id, name)"
                                       " DO UPDATE SET last_at = excluded.last_at", -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_int64(q, 1, account_id);
        sqlite3_bind_text(q, 2, username.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    return held;
}

static bool session_user(const Request& request, Account& account) {
    const std::string token = cookie_value(request, "basement_session");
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
            live = account.status == "active" && !account.role.empty() && account.role != "disabled" &&
                   revoked.empty() && expires > utc_iso();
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
    const std::string token = cookie_value(request, "basement_session");
    if (token.empty()) return false;
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT a.signing_key FROM desk_sessions s JOIN accounts a"
                               " ON a.id = s.account_id WHERE s.token_hash=? AND"
                               " COALESCE(s.revoked_at,'')='' AND s.expires_at>?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, utc_iso().c_str(), -1, SQLITE_TRANSIENT);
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

// One signing key per account. The key route is reachable before a session, like /sign-in and /sign-up:
// without a session cookie it stores a pending signing_key for 15 minutes and sets a pending cookie, with no
// session, no account and no authority. The account form that creates a session binds that key; on an account
// that already has a key, the same key is idempotent and a different key is refused by name as
// signing-key-already-registered. Every protected route after that still verifies the account key's signature.
static bool session_signing_key_set(const Request& request, const std::string& signing_key, std::string& error) {
    const std::string token = cookie_value(request, "basement_session");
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
                               " COALESCE(s.revoked_at,'')='' AND s.expires_at>?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, sha256_hex(token).c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, utc_iso().c_str(), -1, SQLITE_TRANSIENT);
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

// `where` is what the refusal row says when the path is not the whole story: a `nonce-store-busy` carries
// SQLite's own error text, so the next occurrence names its cause instead of repeating a guess.
struct SignatureCheck { bool ok = true; int status = 200; std::string code, detail, where; };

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
    // The bridge key covers the whole collab surface, read and write: a row the bridge wrote is one it can
    // read back. Narrowing this to the exact POST path is what left a collab row write-only.
    const bool bridge_path = request.path.rfind("/api/collab", 0) == 0 ||
                             request.path.rfind("/api/enrichment", 0) == 0;
    const bool bridge = bridge_path && key_header == g_bridge_fingerprint;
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
        return fail(401, "signature-required", "send X-Basement-Signature, X-Basement-Time, X-Basement-Nonce and X-Basement-Key");
    const long long when = atoll(stamp.c_str());
    if (when <= 0 || llabs(static_cast<long long>(time(nullptr)) - when) > 300)
        return fail(401, "signature-stale", "the request time is outside 300 seconds");
    if (key_header != key_fp)
        return fail(401, "signature-key", "X-Basement-Key does not name the key that must sign this request");
    if (nonce.size() < 16 || nonce.size() > 128)
        return fail(401, "signature-nonce", "the nonce must be 16 to 128 characters");
    sqlite3* db = db_open();
    if (!db) return fail(503, "store-unavailable", "the nonce store cannot be opened");
    struct DbGuard { sqlite3* db; ~DbGuard() { if (db) sqlite3_close(db); } } db_guard{db};
    // A nonce that could not be *written* is not a nonce that was already used. This used to start at
    // `replay = true` and only clear it when the insert visibly succeeded, so a busy store — the ordinary state
    // when several writers arrive at once — was reported as `signature-replay`, a 401 no client may retry, and
    // the request's words were dropped for good. Measured 2026-12-17T13:46Z: four sends started in the same
    // second on this store, three landed and the fourth was told its fresh 16-byte nonce was already used.
    // Now: SQLITE_DONE with no change is a replay; any failure to record the nonce is `nonce-store-busy`, a
    // 503 the caller is told to retry, because it is a property of the store and not of the request.
    sqlite3_stmt* q = nullptr;
    bool replay = false, nonce_unrecorded = false;
    // The reason travels with the refusal. A 503 that says only "the store is busy" has been read three times
    // this session as three different faults (descriptor exhaustion, a WAL lock, a double close); the store's own
    // rc and message is what tells them apart, so it is carried in the detail instead of guessed at afterwards.
    std::string nonce_reason;
    const int prepared = sqlite3_prepare_v2(db, "INSERT OR IGNORE INTO request_nonces(nonce, at) VALUES(?,?)", -1, &q, nullptr);
    if (prepared == SQLITE_OK) {
        sqlite3_bind_text(q, 1, nonce.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, utc_iso().c_str(), -1, SQLITE_TRANSIENT);
        const int step = sqlite3_step(q);
        if (step == SQLITE_DONE) {
            replay = sqlite3_changes(db) == 0;
        } else {
            nonce_unrecorded = true;
            nonce_reason = "step rc=" + std::to_string(step) + " " + sqlite3_errmsg(db);
        }
        sqlite3_finalize(q);
    } else {
        nonce_unrecorded = true;
        nonce_reason = "prepare rc=" + std::to_string(prepared) + " " + sqlite3_errmsg(db);
    }
    exec(db, ("DELETE FROM request_nonces WHERE at < '" + utc_iso_offset(-600) + "'").c_str());
    if (nonce_unrecorded)
        return fail(503, "nonce-store-busy", "the request nonce could not be recorded; the store is busy — retry: " + nonce_reason);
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

// How much is in each of the six declared memory planes, published so a plane nobody writes is a READING and
// not an absence a reader has to guess at. This is a count, not a claim that the plane is modelled: the
// civilian fills `working`, `episodic` and `social` from its own tick — `social` from the bridge-posted collab
// rows the body's ear carries in, one `person:<name>` row per speaker (probe
// probes/2026-12-17-social-plane-from-hearing.sh) — and the family module it ports
// (openlock_modern/tools/cua_civilian.py) defines no writer for the other three (`semantic`, `procedural`,
// `autobiographical`), so they stay empty here until a contract exists to implement. A reader that sees
// semantic:0 is told exactly that; before this, the six were published as names only and an empty plane was
// indistinguishable from a plane nobody had looked at. `written_by_civilian` marks the three the tick feeds,
// so the surface says which rows are the civilian's life and which are somebody else's probe.
static std::string planes_json(sqlite3* db) {
    std::string out = "{\"planes\":[";
    for (size_t i = 0; i < sizeof(kPlaneNames) / sizeof(kPlaneNames[0]); ++i) {
        const std::string name = kPlaneNames[i];
        long long rows = 0;
        std::string newest_at;
        if (db) {
            sqlite3_stmt* q = nullptr;
            const std::string sql = "SELECT count(*), COALESCE(max(at),'') FROM plane_" + name;
            if (sqlite3_prepare_v2(db, sql.c_str(), -1, &q, nullptr) == SQLITE_OK &&
                sqlite3_step(q) == SQLITE_ROW) {
                rows = sqlite3_column_int64(q, 0);
                const unsigned char* at = sqlite3_column_text(q, 1);
                if (at) newest_at = reinterpret_cast<const char*>(at);
            }
            if (q) sqlite3_finalize(q);
        }
        if (i) out += ",";
        out += "{\"plane\":\"" + name + "\",\"rows\":" + std::to_string(rows) + ",\"newest_at\":\"" +
               json_escape(newest_at) + "\",\"written_by_civilian\":" +
               ((name == "working" || name == "episodic" || name == "social") ? "true" : "false") + "}";
    }
    return out + "]}";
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

// A small JSON reader is enough here: the response carries choices[0].message with an optional
// tool_calls array whose function.arguments is itself a JSON string. It is declared here because the routine
// engine below reads its steps with it, and this file keeps one reader rather than a second copy per caller.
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
static bool jparse(const std::string& b, size_t& i, Jv& v);

// ------------------------------------------------------------ the civilian's own cadence (RESTORE-0003)
// The owner's objection on 2026-12-16 was concrete: the harness answers a message and then does nothing until
// the next one. A civilian that only lives while it is being spoken to is not living on a cadence; an idle
// civilian stops existing. This block is the smallest honest answer: one durable life state with the family's
// five needs, the family's failure ladder, needs-first care, and a cadence that advances whether or not anyone
// is watching. It is a port of the family module (`openlock_modern/tools/cua_civilian.py`: NEEDS, DECAY,
// SEEK/DEGRADED/ILL, condition(), capacity(), decay(), choose()), not a second opinion about them.
//
// What it does not claim: this is this harness's own life state, not a proof of a thousand-worker cohort. The
// tick is a stored row and a cadence thread, so a restart resumes the same tick count instead of resetting the
// civilian to a fresh birth — which is what CGA-01 (durable individual state across restart) actually asks for.
static const char* kCitizenNeeds[] = {"food", "rest", "warmth", "health", "shelter"};
static const double kCitizenDecay[] = {0.012, 0.010, 0.008, 0.004, 0.006};
static const double kCitizenDefault[] = {0.82, 0.78, 0.86, 0.90, 0.80};
static const char* kCitizenCareActions[] = {"eat", "rest", "warm", "treat", "shelter"};
static const double kCitizenSeek = 0.62;      // below this, care comes before any offered work
static const double kCitizenDegraded = 0.35;  // the failure ladder's first rung
static const double kCitizenIll = 0.12;       // the second rung
static const long long kCitizenTickSeconds = 300;
// How many ticks a claim may be held without settling before it is released and offered again. Six is a day at the
// module's own cadence: long enough that a step the worker is genuinely running is never taken away from it, short
// enough that a jam is a morning rather than a life. The number is this office's, stated here because the module
// has no equivalent field to copy — its `delegated` list re-reads the queue every tick instead of holding a claim.
static const long long kCitizenClaimTicks = 6;

static long long epoch_now() { return static_cast<long long>(time(nullptr)); }

static double clamp01(double value) {
    if (value < 0.0) return 0.0;
    if (value > 1.0) return 1.0;
    return value;
}

static std::string citizen_condition(const double needs[5]) {
    bool dead_value = needs[3] <= 0.0;
    if (dead_value) return "dead";
    for (int i = 0; i < 5; ++i)
        if (needs[i] < kCitizenIll) return "illness";
    for (int i = 0; i < 5; ++i)
        if (needs[i] < kCitizenDegraded) return "degraded";
    return "ok";
}

static double citizen_capacity(const std::string& condition) {
    if (condition == "dead" || condition == "illness") return 0.0;
    if (condition == "degraded") return 0.5;
    return 1.0;
}

static void citizen_defaults(double needs[5]) {
    for (int i = 0; i < 5; ++i) needs[i] = kCitizenDefault[i];
}

// The module's work counter (new_state: {"planned","declined","completed"}). The port stored `{}`, so a reading
// could not say whether the civilian had ever planned or completed anything — an empty object is not a zero.
static std::string citizen_work_defaults() { return "{\"planned\":0,\"declined\":0,\"completed\":0,\"failed\":0}"; }

// One cadence tick: every need falls by its declared rate, and deprivation itself costs health. A need that has
// already run out does not decay below zero, because a state of -0.4 in food describes nothing a person is in.
static void citizen_decay(double needs[5]) {
    int deprived = 0;
    for (int i = 0; i < 5; ++i) {
        needs[i] = clamp01(needs[i] - kCitizenDecay[i]);
        if (i != 3 && needs[i] < kCitizenIll) ++deprived;
    }
    if (deprived > 0) needs[3] = clamp01(needs[3] - 0.02 * deprived);
}

struct CitizenState {
    double needs[5] = {0, 0, 0, 0, 0};
    long long tick = 0, life_index = 0;
    std::string condition = "ok";
    double capacity = 1.0;
    // The last decisions, the family module's own bound. A life that only keeps its current need values cannot
    // say what it did or why, so the row keeps the tail of its own history instead of the store keeping nothing.
    std::string history = "[]";
    std::string work = "{\"planned\":0,\"declined\":0,\"completed\":0,\"failed\":0}";
    // The job this civilian has taken and is waiting on, named by its opportunity id (an assignment id here), and
    // the module's `completed`/`declinedJobs` lists. Without a claim a tick can only narrate work; with it the
    // assignment worker executes the job and the next tick reads the resulting state, so `completed` counts an
    // observed outcome rather than an intention (cua_civilian.complete_work: "only an observed outcome completes
    // it").
    std::string claim;
    // How many ticks the current claim has been held. The module re-reads its queue every tick and its `delegated`
    // list is written at the moment of acceptance, so a job that never finishes is still remembered as accepted; a
    // single `claim` field cannot represent that, and an assignment the worker leaves `active` would otherwise be
    // held forever and never offered again (measured by probes/2026-12-17-claim-never-settles.sh). The age is what
    // makes the release a bounded rule instead of a silent surrender.
    long long claim_ticks = 0;
    std::string jobs = "{\"completed\":[],\"declined\":[],\"failed\":[]}";
    bool found = false;
};

// A stored history is repaired before it is ever published, because a corrupt row must not be able to break the
// page that reads it. The earlier port appended a whole entry list without closing the outer array, so a live row
// held `[[{…},{…}]` — one bracket short — and `/health` answered invalid JSON to every reader (measured
// 2026-12-17: `Expecting ',' delimiter` at char 4483 of the live document). Losing a life's record is worse than
// salvaging it, so each balanced `{…}` object is kept and the array is rebuilt around them; only a row with no
// salvageable entry at all becomes `[]`, and that is a named refusal rather than a silent truncation.
static std::string citizen_history_repair(const std::string& history) {
    std::string out;
    long long kept = 0;
    int depth = 0;
    size_t start = std::string::npos;
    for (size_t i = 0; i < history.size(); ++i) {
        const char c = history[i];
        if (c == '{') {
            if (depth == 0) start = i;
            ++depth;
        } else if (c == '}') {
            if (depth > 0) --depth;
            if (depth == 0 && start != std::string::npos) {
                const std::string entry = history.substr(start, i - start + 1);
                if (kept) out += ",";
                out += entry;
                ++kept;
                start = std::string::npos;
            }
        }
    }
    return "[" + out + "]";
}

static bool citizen_open(sqlite3* db) {
    bool ok = exec(db,
                   "CREATE TABLE IF NOT EXISTS civilian(id INTEGER PRIMARY KEY, needs TEXT NOT NULL,"
                   " tick INTEGER NOT NULL DEFAULT 0, condition TEXT NOT NULL DEFAULT 'ok',"
                   " capacity REAL NOT NULL DEFAULT 1.0, life_index INTEGER NOT NULL DEFAULT 0,"
                   " next_at INTEGER NOT NULL DEFAULT 0, at TEXT NOT NULL,"
                   " history TEXT NOT NULL DEFAULT '[]', work TEXT NOT NULL DEFAULT '{}');");
    // The last decisions, so the record says what a civilian chose and why instead of only where its needs
    // stand. HISTORY_LIMIT is the family module's own bound (cua_civilian.py), so the row cannot grow without
    // end the way an append-only list would.
    exec(db, "ALTER TABLE civilian ADD COLUMN history TEXT NOT NULL DEFAULT '[]'");
    exec(db, "ALTER TABLE civilian ADD COLUMN work TEXT NOT NULL DEFAULT '{}'");
    // The job in hand and the jobs already finished or refused, as the module keeps them (`completed`,
    // `declinedJobs`). `claim` names the assignment this civilian took, so the record can say which one it is
    // waiting on instead of only that it is busy.
    exec(db, "ALTER TABLE civilian ADD COLUMN claim TEXT NOT NULL DEFAULT ''");
    exec(db, "ALTER TABLE civilian ADD COLUMN claim_ticks INTEGER NOT NULL DEFAULT 0");
    exec(db, "ALTER TABLE civilian ADD COLUMN jobs TEXT NOT NULL DEFAULT '{}'");
    return ok;
}

// A civilian with no row is not a fresh newborn on every restart: the first read seeds the declared defaults
// once and stores them, so the second read is the same person.
// A counter or list object written before a key existed keeps every value it already holds and gains the missing
// key at its declared empty value. The two call sites that read this row each carried their own
// `empty() || "{}"` check, and neither covered a *partial* row — so the store this office actually runs on
// (`{"planned":19,"declined":0,"completed":0}` with `jobs` holding two lists) was emitted by /health exactly as
// stored, indistinguishable from a record that predates the key. The declared object is the shape; the stored one
// is that shape plus whatever it learned.
static std::string citizen_shape_upgrade(const std::string& stored, const std::string& declared) {
    if (stored.empty() || stored == "{}") return declared;
    std::string out = stored;
    size_t at = 0;
    while ((at = declared.find('"', at)) != std::string::npos) {
        const size_t key_end = declared.find('"', at + 1);
        if (key_end == std::string::npos) break;
        const std::string key = declared.substr(at + 1, key_end - at - 1);
        const size_t colon = declared.find(':', key_end);
        if (colon == std::string::npos) break;
        const size_t value_end = declared.find_first_of(",}", colon + 1);
        if (value_end == std::string::npos) break;
        // The declared defaults are a number or an empty list, never nested, so the value is read as text.
        const std::string value = declared.substr(colon + 1, value_end - colon - 1);
        at = value_end;
        if (out.find("\"" + key + "\":") != std::string::npos) continue;
        const size_t close = out.rfind('}');
        if (close == std::string::npos) return declared;
        out.insert(close, ",\"" + key + "\":" + value);
    }
    return out;
}

static bool citizen_load(sqlite3* db, CitizenState& out) {
    out.found = false;
    citizen_defaults(out.needs);
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT needs, tick, condition, capacity, life_index, history, work,"
                               " claim, jobs, claim_ticks FROM civilian WHERE id = 1", -1, &q, nullptr) != SQLITE_OK)
        return false;
    if (sqlite3_step(q) == SQLITE_ROW) {
        const std::string needs = column_text(q, 0);
        for (int i = 0; i < 5; ++i) {
            size_t at = needs.find(std::string("\"") + kCitizenNeeds[i] + "\":");
            if (at == std::string::npos) continue;
            out.needs[i] = clamp01(strtod(needs.c_str() + at + strlen(kCitizenNeeds[i]) + 3, nullptr));
        }
        out.tick = sqlite3_column_int64(q, 1);
        out.condition = column_text(q, 2);
        out.capacity = sqlite3_column_double(q, 3);
        out.life_index = sqlite3_column_int64(q, 4);
        const std::string stored_history = column_text(q, 5);
        out.history = citizen_history_repair(stored_history);
        out.work = column_text(q, 6);
        out.claim = column_text(q, 7);
        out.jobs = column_text(q, 8);
        out.claim_ticks = sqlite3_column_int64(q, 9);
        if (out.history.empty()) out.history = "[]";
        // The work counter is the module's three counts, not an empty object. A row written by the earlier port
        // holds `{}`, which reads as "nothing ever planned" without distinguishing it from "never recorded"; the
        // declared zeroes are what the module's new_state starts from.
        out.work = citizen_shape_upgrade(out.work, citizen_work_defaults());
        // A row written before the jobs columns holds `{}`. The declared empty lists are what the module's
        // new_state starts from, and an empty object is not "no jobs" — it is "never recorded", the same
        // distinction the work counter already had to make. A *partial* row keeps its lists and gains the ones
        // added after it was written, so the shape a reader sees is always the declared one.
        out.jobs = citizen_shape_upgrade(out.jobs, "{\"completed\":[],\"declined\":[],\"failed\":[]}");
        out.found = true;
    }
    sqlite3_finalize(q);
    return true;
}

static std::string citizen_needs_json(const double needs[5]) {
    std::string out = "{";
    char buffer[32];
    for (int i = 0; i < 5; ++i) {
        if (i) out += ",";
        snprintf(buffer, sizeof(buffer), "%.3f", needs[i]);
        out += std::string("\"") + kCitizenNeeds[i] + "\":" + buffer;
    }
    return out + "}";
}

// A voice that outlives the row. The store is the record, and a row that is replaced is indistinguishable from a
// row that was never written — `INSERT OR REPLACE` cannot tell them apart, and the office lost 116 ticks and a
// 62-entry history that way on 2026-12-17 (logs/authority/2026-12-17-live-civilian-row-reset.jsonl). This file is
// written *beside* the store, on every tick, and read when a tick finds a life that is suspiciously young. It is
// evidence, not authority: it never restores a row, it only lets a tick refuse to number a life that restarted.
// Every ground it reads carries its absolute path, and an unreadable voice falls through to the old behaviour
// instead of blocking ticks (self-edit on this harness must not be able to stop the civilian's life).
static std::string citizen_voice_path() { return g_data + "/civilian.voice.json"; }

static bool citizen_voice_write(const CitizenState& state) {
    std::ofstream out(citizen_voice_path(), std::ios::trunc);
    if (!out) return false;
    out << "{\"tick\":" << state.tick << ",\"life_index\":" << state.life_index
        << ",\"history_bytes\":" << state.history.size() << ",\"at\":\"" << utc_iso() << "\"}\n";
    out.close();
    return static_cast<bool>(out);
}

// {read, tick, life_index, history_bytes}: read is false when the file is absent or does not hold the three keys,
// which is a missing witness and not a zero life.
static void citizen_voice_read(bool& read, long long& tick, long long& life_index, long long& history_bytes) {
    read = false; tick = 0; life_index = 0; history_bytes = 0;
    std::ifstream in(citizen_voice_path());
    if (!in) return;
    std::string body((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    auto number = [&](const char* key, long long& into) -> bool {
        const size_t at = body.find(std::string("\"") + key + "\":");
        if (at == std::string::npos) return false;
        into = strtoll(body.c_str() + at + strlen(key) + 3, nullptr, 10);
        return true;
    };
    long long t = 0, l = 0, h = 0;
    if (!number("tick", t) || !number("life_index", l) || !number("history_bytes", h)) return;
    read = true; tick = t; life_index = l; history_bytes = h;
}

// The gap between what the store says and what the voice remembers. Only one shape is refused: the store reports
// a younger life than the voice remembers. A store that is *ahead* is the ordinary case (the voice is written
// after the row) and an absent voice is a missing witness, both of which fall through without a refusal.
static bool citizen_restart_detected(const CitizenState& state, std::string& detail) {
    bool read = false;
    long long tick = 0, life_index = 0, history_bytes = 0;
    citizen_voice_read(read, tick, life_index, history_bytes);
    if (!read) return false;
    if (state.tick >= tick) return false;
    detail = "{\"refused\":\"civilian-shape-gap\",\"store\":{\"tick\":" + std::to_string(state.tick) +
             ",\"life_index\":" + std::to_string(state.life_index) + ",\"history_bytes\":" +
             std::to_string(state.history.size()) + "},\"voice\":{\"tick\":" + std::to_string(tick) +
             ",\"life_index\":" + std::to_string(life_index) + ",\"history_bytes\":" +
             std::to_string(history_bytes) + "},\"voice_path\":\"" + json_escape(citizen_voice_path()) +
             "\",\"store_path\":\"" + json_escape(db_path()) +
             "\",\"to_accept\":\"if the younger life is deliberate, remove the voice and the next tick writes the "
             "store as it now stands: " + json_escape(citizen_voice_path()) + "\"}";
    return true;
}

static bool citizen_save(sqlite3* db, const CitizenState& state, long long next_at) {
    sqlite3_stmt* q = nullptr;
    bool ok = false;
    if (sqlite3_prepare_v2(db, "INSERT OR REPLACE INTO civilian(id, needs, tick, condition, capacity,"
                               " life_index, next_at, at, history, work, claim, claim_ticks, jobs)"
                               " VALUES(1,?,?,?,?,?,?,?,?,?,?,?,?)", -1, &q, nullptr) == SQLITE_OK) {
        const std::string needs = citizen_needs_json(state.needs), at = utc_iso();
        sqlite3_bind_text(q, 1, needs.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, state.tick);
        sqlite3_bind_text(q, 3, state.condition.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_double(q, 4, state.capacity);
        sqlite3_bind_int64(q, 5, state.life_index);
        sqlite3_bind_int64(q, 6, next_at);
        sqlite3_bind_text(q, 7, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 8, state.history.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 9, state.work.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 10, state.claim.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 11, state.claim_ticks);
        sqlite3_bind_text(q, 12, state.jobs.c_str(), -1, SQLITE_TRANSIENT);
        ok = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    return ok;
}

// The module's ordinary-life rotation (cua_civilian.choose, the `stable` agenda and its `life_index % len` pick).
// When nothing is urgent and no work is offered, a civilian does not stop living: it explores, observes or waits,
// and which one is a function of how many ticks it has lived, so the choice is deterministic and replayable
// rather than a fresh opinion per tick. This is the step the port dropped — before it, every well tick returned
// one word, "rest", and the row could not say what the civilian actually did with its day.
struct CitizenLife { const char* action; const char* reason; int score; };
static const CitizenLife kCitizenLife[] = {
    {"explore", "no work is offered; self-directed exploration", 55},
    {"observe", "no work is offered; observation can precede a choice", 40},
    {"wait", "no urgent need and no offered work; waiting is deliberate", 5},
};
static const size_t kCitizenLifeCount = sizeof(kCitizenLife) / sizeof(kCitizenLife[0]);

static void citizen_life_choice(long long life_index, std::string& action, std::string& reason) {
    const size_t which = static_cast<size_t>(life_index < 0 ? 0 : life_index) % kCitizenLifeCount;
    action = kCitizenLife[which].action;
    reason = kCitizenLife[which].reason;
}

// The module's agenda when a job is offered that the civilian may not take (cua_civilian.choose): the decline
// entry sits at index 0 and the ordinary day follows it, so the pick is `life_index % len(agenda)` over four
// entries instead of three. That is what makes a refusal happen ONCE in a rotation rather than on every tick —
// "a blocked job is answered once in the rotation, never on every tick" — and it is why the stable entries move
// under the refusal instead of being re-picked from a separate cycle. Returns true when the refusal was chosen.
static bool citizen_decline_choice(long long life_index, const std::string& decline_reason,
                                   std::string& action, std::string& reason) {
    const size_t agenda = kCitizenLifeCount + 1;
    const size_t which = static_cast<size_t>(life_index < 0 ? 0 : life_index) % agenda;
    if (which == 0) {
        action = "decline";
        reason = decline_reason;
        return true;
    }
    action = kCitizenLife[which - 1].action;
    reason = kCitizenLife[which - 1].reason;
    return false;
}

// The offered jobs are this office's own assignment queue — the work the harness is actually carrying, in the queue
// its worker executes. The module takes them from a `opportunities` list it is handed; this host's equivalent is
// the rows in `assignments`, so the citizen chooses from real work instead of a list invented to make it look busy.
//
// A routine's own firing is excluded by name: that assignment is the harness's cadence under the routine's own
// guard, already executed by the worker, and claiming it would make the citizen the author of a task nobody chose.
// A job's state is part of the offer. The module reads it in `_work_candidate` ("already complete", "already
// delegated") and the decline rung's reason names it, so the port carries it instead of re-deriving it at the
// point of use — a second reading of the queue could disagree with the first.
struct CitizenOffer {
    std::string id, title, reason, state;
    long long priority = 0;   // the module's declared priority; the ranked key, not a guess at distance
    bool eligible = true;
};

// `claim` is the job already in hand. A job being worked is not offered again: the module's `delegated` list plays
// the same part, and without it a slow step would be re-planned on every tick and `planned` would count one job
// many times (measured on a scratch store before this guard existed).
static void citizen_offers(const std::string& jobs, const std::string& claim, std::vector<CitizenOffer>& out) {
    out.clear();
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    // Offered work is a job that has not finished: "suspended" is the row the POST handler stores for work meant
    // for the civilian (the worker leaves it alone until a claim resumes it), and "active" is a job already in
    // hand. The first version of this query read only 'active', so every offered row was invisible and the citizen
    // still had an empty day — measured on a scratch store.
    // `blocked` is read too, and that is the whole point of this query: a job the office could not carry is
    // live work the civilian may not take, and it is the only producer of the module's decline rung on this host
    // (cua_civilian.choose puts every blocked offer in the agenda and refuses it once). Offering only the runnable
    // rows made `declined` unreachable: measured 2026-12-17, the counter sat at zero beside a queue that already
    // held three blocked rows naming their own reasons.
    if (sqlite3_prepare_v2(db, "SELECT id, title, objective, authority, state, blocked_reason, priority FROM assignments"
                               " WHERE state IN ('active','suspended','blocked')"
                               " ORDER BY created_at, id", -1, &q, nullptr) == SQLITE_OK) {
        while (sqlite3_step(q) == SQLITE_ROW) {
            const std::string authority = column_text(q, 3);
            if (authority == "routine") continue;
            CitizenOffer row;
            row.id = column_text(q, 0);
            row.title = column_text(q, 1);
            const std::string objective = column_text(q, 2);
            row.state = column_text(q, 4);
            row.priority = sqlite3_column_int64(q, 6);
            // The module asks once: a job already completed or refused is not offered again (cua_civilian
            // `_work_candidate`, `completed`/`declinedJobs`). The lists are matched by quoted id so one id cannot
            // match inside another.
            if (jobs.find("\"" + row.id + "\"") != std::string::npos) continue;
            if (!claim.empty() && claim == row.id) continue;
            if (row.state == "blocked") {
                // The module's "blocked by <requirement>" reason. This host's requirement is whatever its own row
                // says jammed, so the reason carries the office's recorded jam instead of an invented one.
                const std::string jam = column_text(q, 5);
                row.reason = "the office could not carry " + row.title + (jam.empty() ? ": no reason recorded"
                                                                                       : ": " + jam);
                row.eligible = false;
            } else {
                row.reason = objective.empty() ? ("the office is carrying " + row.title)
                                               : ("the office is carrying " + row.title + ": " + objective);
            }
            out.push_back(row);
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

// The job in hand is read from the queue, never from the citizen's own word for it: an assignment the worker has
// finished completes the work and one that failed is refused, which is what the module means by "only an observed
// outcome completes it" (cua_civilian.complete_work). A claim whose row is still active is still being worked.
enum CitizenOutcome { CITIZEN_CLAIM_NONE = 0, CITIZEN_CLAIM_DONE = 1, CITIZEN_CLAIM_FAILED = 2 };

static int citizen_claim_state(const std::string& claim) {
    if (claim.empty()) return CITIZEN_CLAIM_NONE;
    int outcome = CITIZEN_CLAIM_NONE;
    sqlite3* db = db_open();
    if (!db) return CITIZEN_CLAIM_NONE;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT state FROM assignments WHERE id = ?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, claim.c_str(), -1, SQLITE_TRANSIENT);
        outcome = CITIZEN_CLAIM_FAILED;  // a claim whose row is gone did not finish
        if (sqlite3_step(q) == SQLITE_ROW) {
            const std::string state = column_text(q, 0);
            if (state == "completed") outcome = CITIZEN_CLAIM_DONE;
            else if (state == "active") outcome = CITIZEN_CLAIM_NONE;
            else outcome = CITIZEN_CLAIM_FAILED;
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return outcome;
}

// Needs first, then offered work, then an ordinary-life choice — the module's own order (cua_civilian.choose).
// Care is chosen for the lowest need below the SEEK floor; above it the civilian takes the work the office is
// carrying, or, when every offered job is blocked by its own state, spends one turn of the rotation refusing it
// instead of asking again on every tick.
static int citizen_choose(const double needs[5], const std::string& condition, long long life_index,
                          const std::string& jobs, const std::string& held, std::string& reason,
                          std::string& life_action, std::string& claim,
                          std::vector<std::string>& declined) {
    if (condition == "dead") { reason = "health reached zero on the failure ladder"; return -1; }
    int worst = -1;
    for (int i = 0; i < 5; ++i) {
        if (needs[i] < kCitizenSeek && (worst < 0 || needs[i] < needs[worst])) worst = i;
    }
    if (worst >= 0) {
        char buffer[96];
        snprintf(buffer, sizeof(buffer), "%s is %.2f; %s is the lowest need", kCitizenNeeds[worst],
                 needs[worst], kCitizenCareActions[worst]);
        reason = buffer;
        return worst;
    }
    // Offered work ranks above the ordinary day. `claim` is filled so the caller stores which job was taken and
    // the assignment worker executes it; an empty queue falls through to the rotation below, unchanged.
    std::vector<CitizenOffer> offers;
    citizen_offers(jobs, held, offers);
    // The module splits the offers into eligible and blocked work (`cua_civilian.choose`), and an illness cannot
    // take work at all: `_work_candidate` marks it `blocked by condition <c>`. This port offered every queued row
    // regardless, so a civilian at capacity 0 took the job, the worker failed it, and the tick counted a step
    // failure as a refusal the civilian never made (measured 2026-12-17 on a scratch store).
    const bool may_work = condition != "illness" && condition != "dead";
    std::vector<CitizenOffer> eligible;
    for (const CitizenOffer& row : offers) if (may_work && row.eligible) eligible.push_back(row);
    // The module ranks eligible work before it picks: `sorted(eligible_work, key=lambda row: (-row["score"],
    // row["id"]))` in cua_civilian.choose, so the highest utility wins and ties are broken by id. This host has a
    // queue and no site graph, so its utility is the part the row actually declares — priority — and the rest of
    // the module's score (skillFit, ownership, distance) is not invented here. Before this, the port took
    // `eligible.front()` in created_at order, which is a difference in WHICH job is chosen, not in whether work is
    // taken: the work-lifecycle probe named it as the next slice and this is that slice.
    // The module's tie-break is `row["id"]`, but its ids are `work:<opportunity>` in its own namespace, where the
    // order carries meaning. This host's assignment ids are random (`asg-<hex>`), so sorting ties by id would
    // reshuffle live work for no reason at all. The tie-break here is therefore the queue's own order —
    // created_at, id, which the offer query already applies and which is exactly what this port used before —
    // carried by stable_sort. Priority is the only thing this slice changes.
    std::stable_sort(eligible.begin(), eligible.end(), [](const CitizenOffer& a, const CitizenOffer& b) {
        return a.priority > b.priority;   // the module's -score; ties keep the queue's created_at order
    });
    if (!eligible.empty()) {
        claim = eligible.front().id;
        reason = eligible.front().reason;
        life_action = "work";
        return -3;
    }
    // The module's decline rung: `blocked_work` is every offer the civilian may not take, and when nothing is
    // eligible the agenda leads with a refusal that names them. On this host the blocked offer is a row of the
    // office's own queue whose state says it could not be carried, so the refusal names the jam the office
    // recorded rather than a requirement list invented here.
    //
    // An ill civilian is NOT a refusal. The module's `blocked_work` does include `blocked by condition illness`,
    // but such a civilian always has a need below the care floor (ILL 0.12 < SEEK 0.62), so on that branch the
    // care rung above has already answered and this code is unreachable for it — the module's own arithmetic, not
    // an omission. The refusal here is the queue's, and the job stays in the queue untouched either way.
    std::vector<CitizenOffer> blocked;
    for (const CitizenOffer& row : offers)
        if (!row.eligible) blocked.push_back(row);
    if (!blocked.empty()) {
        std::string joined;
        for (size_t i = 0; i < blocked.size(); ++i) {
            if (i) joined += "; ";
            joined += blocked[i].reason;
        }
        if (citizen_decline_choice(life_index, "every offered job is blocked: " + joined, life_action, reason)) {
            // `record_declined_job` adds the job to `declinedJobs` so the driver asks once. The rows are recorded
            // through the caller's `declined` out-list, which is the same list the module writes.
            declined.clear();
            for (const CitizenOffer& row : blocked) declined.push_back(row.id);
            return -4;
        }
        return -2;
    }
    citizen_life_choice(life_index, life_action, reason);
    return -2;
}

// The family module's own recovery amounts (cua_civilian.apply_decision), in kCitizenNeeds order: food, rest,
// warmth, health, shelter. Rest also restores a little health, as the module declares; every other care act
// restores only the need it names.
static void citizen_apply_care(double needs[5], int need_index) {
    static const double kRecovery[5] = {0.45, 0.55, 0.50, 0.50, 0.50};
    if (need_index < 0 || need_index > 4) return;
    needs[need_index] = clamp01(needs[need_index] + kRecovery[need_index]);
    if (need_index == 1) needs[3] = clamp01(needs[3] + 0.02);
}

// The module's work counter, bumped by key. The row is a small JSON object written by this file alone, so the value
// is found and replaced in place; a key that is absent is a row from before the counter existed, and it starts at
// one rather than being silently dropped.
static void citizen_work_bump(std::string& work, const std::string& key) {
    if (work.empty() || work == "{}") work = citizen_work_defaults();
    // A row written before a key existed keeps its other counts: the missing key is added at zero rather than
    // swallowing the bump (the `failed` key was added on 2026-12-17 and an older row would have lost it).
    const std::string needle = "\"" + key + "\":";
    size_t at = work.find(needle);
    if (at == std::string::npos) {
        const size_t close = work.rfind('}');
        if (close == std::string::npos) return;
        work.insert(close, ",\"" + key + "\":0");
        at = work.find(needle);
        if (at == std::string::npos) return;
    }
    const size_t from = at + needle.size();
    long long value = strtoll(work.c_str() + from, nullptr, 10) + 1;
    const size_t end = work.find_first_of(",}", from);
    if (end == std::string::npos) return;
    work.replace(from, end - from, std::to_string(value));
}

// The module's `completed` / `declinedJobs` lists, kept as two arrays of ids. An id is recorded once — a job that
// finished is not finished twice — which is the `dict.fromkeys` the module uses for the same reason.
static void citizen_job_record(std::string& jobs, const std::string& list, const std::string& id) {
    if (id.empty()) return;
    if (jobs.empty() || jobs == "{}") jobs = "{\"completed\":[],\"declined\":[],\"failed\":[]}";
    if (jobs.find("\"" + id + "\"") != std::string::npos) return;
    const std::string key = "\"" + list + "\":";
    size_t at = jobs.find(key);
    if (at == std::string::npos) {
        // Same upgrade as the counter: a list added after the row was written joins it empty instead of the
        // record being dropped. The `failed` list is the one this protects today.
        const size_t close = jobs.rfind('}');
        if (close == std::string::npos) return;
        jobs.insert(close, ",\"" + list + "\":[]");
        at = jobs.find(key);
        if (at == std::string::npos) return;
    }
    const size_t close = jobs.find(']', at);
    if (close == std::string::npos) return;
    const bool empty = jobs[close - 1] == '[';
    jobs.insert(close, (empty ? "\"" : ",\"") + id + "\"");
}

// The tail of a life, bounded at the family module's HISTORY_LIMIT so the row cannot grow without end. An entry
// is written for a care act or a rung change, which is the same rule the episodic plane already follows: an
// ordinary rest tick is the civilian row's tick count, not an event.
static std::string citizen_history_append(const std::string& history, long long tick, const std::string& action,
                                          const std::string& reason, const std::string& condition,
                                          const std::string& at) {
    std::string entries = history;
    if (entries.empty() || entries == "[]") entries = "";
    else {
        // Both brackets come off: the body is what goes between them. Stripping only the trailing `]` wrapped the
        // whole list in another `[` on every append, and a six-tick row was stored as `[[[[[[{…` — invalid JSON
        // that read as a history nobody could parse (measured 2026-12-17 on a scratch store under bb.new).
        if (!entries.empty() && entries.front() == '[') entries.erase(0, 1);
        if (!entries.empty() && entries.back() == ']') entries.pop_back();
    }
    std::string next = "{\"tick\":" + std::to_string(tick) + ",\"action\":\"" + json_escape(action) +
                       "\",\"reason\":\"" + json_escape(reason) + "\",\"condition\":\"" + json_escape(condition) +
                       "\",\"at\":\"" + json_escape(at) + "\"}";
    // The bound keeps the last 64 entries, which is the module's own limit. The cut is made at an object
    // boundary — the closing brace of the oldest entry and the comma after it — because trimming at the first
    // comma would cut inside the first object and leave the row unparseable. That is what the first version did,
    // and a scratch store proved it by coming back as invalid JSON.
    std::string all = entries.empty() ? next : entries + "," + next;
    long long count = 0;
    for (char c : all)
        if (c == '{') ++count;
    while (count > 64) {
        const size_t brace = all.find('}');
        if (brace == std::string::npos) break;
        size_t after = brace + 1;
        if (after < all.size() && all[after] == ',') ++after;
        all.erase(0, after);
        --count;
    }
    return "[" + all + "]";
}

// One tick of the civilian's life, stored whether or not anybody asked for it. The episodic row is written for
// a decision that did something or for a change of condition, so the record says what happened instead of
// filling the store with identical heartbeat lines.
static std::string citizen_tick_once() {
    sqlite3* db = db_open();
    if (!db) return "{\"refused\":\"store-absent\"}";
    citizen_open(db);
    CitizenState state;
    if (!citizen_load(db, state)) { sqlite3_close(db); return "{\"refused\":\"civilian-unreadable\"}"; }
    // A life that went backwards is not ticked. `INSERT OR REPLACE` rewrote the office's own row on 2026-12-17 and
    // the loss was only visible afterwards, in a history that had shrunk (logs/authority/2026-12-17-live-civilian-
    // row-reset.jsonl, `not_established`: "A live life state that goes backwards is data loss, not drift. The next
    // pass must either find the writer ... or make the boot unable to tick before its pause lands"). The store is
    // what changed, and the writer was never identified, so the guard is placed at the tick: if the store reports a
    // younger life than the voice beside it, the tick refuses and says both readings rather than numbering a
    // newborn over the body of the old life.
    std::string gap;
    if (citizen_restart_detected(state, gap)) {
        sqlite3_close(db);
        // Named where every other refusal in this office is named, so the loss is visible to `/refusals` and to the
        // reads that sweep it instead of living only in a boot's stdout, which nobody keeps.
        refuse_record("civilian-shape-gap", "/civilian/tick");
        return gap;
    }
    state.tick += 1;
    // `life_index` is advanced AFTER the choice, which is the module's own order (cua_civilian.tick: choose()
    // runs on the current index and `life_index` is incremented just before the return). Incrementing first made
    // index 0 unreachable, so the agenda's leading entry was never picked: a blocked job was refused on the
    // rotation's second turn instead of its first, and a fresh civilian never explored on its opening tick
    // (measured 2026-12-17 on a scratch store, tick 2 -> explore where the module opens with the refusal).
    const std::string before = state.condition;
    citizen_decay(state.needs);
    state.condition = citizen_condition(state.needs);
    state.capacity = citizen_capacity(state.condition);
    // The job taken last tick is settled from the queue before anything else: a finished assignment completes the
    // work by its own state, read here rather than assumed. This is the module's `complete_work`, and it is why
    // the counter can say "completed" at all: the citizen waits a tick while the worker runs the step it took.
    //
    // A job that FAILED is not a decline. The module has two different records and this port had conflated them:
    // `record_declined_job` is called when the civilian chooses the decline action ("A job the peer declined is
    // recorded here so the driver asks once, not every tick"), while `complete_work` only ever adds to
    // `completed` — there is no function in `cua_civilian.py` that turns a failed task into `declined`. Counting a
    // broken step as a refusal would say the civilian refused work it had in fact taken, and would put the id in
    // `declinedJobs` so the job was never offered again (measured 2026-12-17 against the module's own functions).
    // Declared before the settlement block because a release happens there and is named in the decision below.
    std::string released_claim;
    if (!state.claim.empty()) {
        const int outcome = citizen_claim_state(state.claim);
        if (outcome == CITIZEN_CLAIM_DONE) {
            citizen_work_bump(state.work, "completed");
            citizen_job_record(state.jobs, "completed", state.claim);
        } else if (outcome == CITIZEN_CLAIM_FAILED) {
            citizen_work_bump(state.work, "failed");
            citizen_job_record(state.jobs, "failed", state.claim);
        }
        if (outcome != CITIZEN_CLAIM_NONE) {
            state.claim.clear();
            state.claim_ticks = 0;
        } else if (++state.claim_ticks >= kCitizenClaimTicks) {
            // The job is not settled and the civilian has held it for the module's patience. The claim is released
            // so the day can continue — and deliberately NOT put in `jobs`, because a job the office's worker never
            // finished is neither completed nor declined: recording it as either would be the conflation this port
            // already had to fix once, and recording it as failed would blacklist a job that was in fact accepted.
            // The release is named in the tick's own reason and in the episodic plane, so a job that keeps jamming
            // is visible as a repeating episode instead of an invisible forever-hold.
            released_claim = state.claim;
            state.claim.clear();
            state.claim_ticks = 0;
        }
    }
    std::string reason, life_action, claim;
    std::vector<std::string> declined;
    const int choice = citizen_choose(state.needs, state.condition, state.life_index, state.jobs, state.claim,
                                      reason, life_action, claim, declined);
    // An ordinary day is a decision too: the choice comes from the module's own rotation, keyed on life_index, and
    // it is recorded instead of being collapsed into one repeated word.
    std::string action = life_action.empty() ? std::string("wait") : life_action;
    if (choice == -1) action = "dead";
    else if (choice == -3) {
        // Work is planned now and completed by the assignment it names, exactly as the module's apply_decision
        // puts it: the tick records the intention, the queue's own state records the outcome.
        action = "work";
        state.claim = claim;
        citizen_work_bump(state.work, "planned");
        // Taking the job is what puts it in front of the worker. A job offered in the queue is "suspended" until
        // somebody takes it, so the claim is the act that makes it runnable; without this the citizen would hold a
        // job nobody executes and `completed` could never rise.
        assignment_set_state(claim, "active", "");
    }
    else if (choice == -4) {
        // The refusal is recorded and the job is left exactly where it is: `record_declined_job` bumps `declined`
        // and adds the id to `declinedJobs`, and the module says nothing about moving or cancelling the peer's work.
        // A blocked row stays blocked, so the office still owns the jam it recorded.
        action = "decline";
        citizen_work_bump(state.work, "declined");
        for (const std::string& id : declined) citizen_job_record(state.jobs, "declined", id);
    }
    else if (choice >= 0) {
        action = kCitizenCareActions[choice];
        // Care has an effect on the state, or "eat" is a word and not an act. Each need recovers by its own
        // declared amount, which is the family module's own table (cua_civilian.apply_decision): a meal is worth
        // more food than a nap is, rest restores a little health, and the other three are equal. A single flat
        // number for every care act made them interchangeable, which is not what the module declares.
        citizen_apply_care(state.needs, choice);
    }
    // A released claim is carried into the record: the decision still happens, but the row says a job was let go
    // and that the office did not settle it, which is a fact about the office and not about the civilian's choice.
    if (!released_claim.empty())
        reason = "released " + released_claim + " after " + std::to_string(kCitizenClaimTicks) +
                 " ticks without an outcome; " + reason;
    // Every tick ends on a decision, so every tick is recorded: the module's `choose` always returns one of care,
    // work, decline, life or terminal. Collapsing the ordinary case into a repeated "rest" left the row unable to
    // say what the day was spent on. The tail is bounded at the module's own HISTORY_LIMIT.
    state.history = citizen_history_append(state.history, state.tick, action, reason, state.condition, utc_iso());
    // The counter is the module's own (cua_civilian.apply_decision): `planned` counts a job taken, `declined` a
    // job refused and `completed` one the queue reports finished. A care act and an ordinary day move no counter,
    // because the module moves none — the earlier port counted every care tick as a plan, which read as work
    // being done when the civilian had only eaten.
    // The rotation advances once the decision is made, never before it (see the top of this tick).
    state.life_index += 1;
    const long long next_at = epoch_now() + kCitizenTickSeconds;
    const bool saved = citizen_save(db, state, next_at);
    sqlite3_close(db);
    if (!saved) return "{\"refused\":\"civilian-unwritable\"}";
    // The voice is written only after the row lands, so it can never claim a tick the store did not keep. A voice
    // that cannot be written is not a failed tick: the life continues and the next tick simply has no witness.
    citizen_voice_write(state);
    // The memory planes are this harness's record of a life: working holds what is being pursued, episodic what
    // happened and how it turned out. Each tick's decision is an episode with its reason and its outcome.
    {
        std::string digest;
        plane_write("episodic", "civilian-tick:" + std::to_string(state.tick),
                    "action " + action + " because " + reason, state.condition, digest);
    }
    // What the body heard is a memory of a person, not only a transcript line. `plane_social` held exactly one
    // row (a 2026-12-08 probe) while the ear had carried real speech into `collab`, so this tick folds the
    // bridge's collab rows into one row per speaker: `person:<name>`, body = the words that person last said
    // and how many times they have been heard. The counter lives in the body because `plane_social` is
    // `(key, body, at, digest)` — it has no `outcome` column (that one is `plane_episodic`'s), so a comment that
    // said the outcome was stored here described a column this table does not have.
    //
    // Why derived here and not posted by the ear: `/api/plane` is behind the owner desk gate (401
    // `desk-signin-required`-class), and only `/api/collab` is open to the bridge key by design. A world body
    // posing as the owner to write memory would be a second door, and widening the owner gate so a game
    // client can write social memory is exactly the boundary this office refuses. So the ear keeps putting the
    // speech where the office already expects it and the civilian — which already owns two planes — derives the
    // social row from it.
    //
    // Bound: at most kCitizenSocialRows collab rows per tick, oldest-unsampled first, so a burst cannot turn
    // one tick into a table rewrite, and a row is never counted twice (its id is remembered in the keyspace
    // `seen:<id>`). A speaker's text is bounded too, so one very long line cannot bloat a plane row.
    {
        static const size_t kCitizenSocialRows = 8;
        static const size_t kCitizenSocialBody = 400;
        sqlite3* sdb = db_open();
        if (sdb) {
            // A migration that fails silently is a table that never exists while the code believes it
            // does. It is refused by name instead, so the next reading of this store shows the cause.
            if (!exec(sdb, "CREATE TABLE IF NOT EXISTS plane_seen(key TEXT PRIMARY KEY, at TEXT NOT NULL)"))
                refuse_record("plane-seen-schema", "/civilian/tick");
            std::vector<std::string> ids, speakers, texts, bare;
            sqlite3_stmt* q = nullptr;
            // The body's speech is named by its own marker, not by an allowlisted controller. The ear has
            // carried the same sentence under two controller names (`bridge` from `say-signed.sh`, `log-tail`
            // from the tail itself), so a list of controllers made real speech invisible while a header could
            // hide it; the narrative marker is what the decoder below already reads, so the query and the
            // decoder now agree on one test. A row the marker cannot name is consumed as heard-without-a-name.
            // Two forms of the same fact are accepted, because the body has posted its speech both ways: the
            // narrative line (`alacripose in the 26.4 world: hello`, where the name is inside the text) and the
            // bare world name in `origin_body` with the said words in `text` (the ear's own JSONL shape, posted
            // under the controller `log-tail`). Neither is an allowlist: both are decoded below, and a row that
            // matches neither is left for whoever wrote it. A desk row with no origin is not body speech.
            const std::string sql =
                // What this folds is what the body HEARD, not what the desk typed. The two earlier shapes were
                // accepted from any row, so every bridge message became "speech": measured 2026-12-17, the desk's
                // own line `Marlowe, Buffy here…` was folded in as `person:desk`, and then a probe tag
                // (`race-1797547414-4`) overwrote it and read `heard 53 times` — 53 desk rows counted as one
                // speaker's words. `collab.speaker` already names which kind of row this is (`desk`, `probe`,
                // or the world body's own account), and `from_agent` carries `desk` for a bridge message, so the
                // fold excludes both by name. A row that is neither a desk line nor an instrument's tag is the
                // body speaking, which is the only thing this plane is for.
                "SELECT c.id, c.from_agent, COALESCE(NULLIF(c.origin_body,''), c.text), c.text FROM collab c"
                " WHERE c.from_agent <> 'desk'"
                "   AND COALESCE(c.speaker,'') NOT IN ('desk','probe')"
                "   AND (instr(COALESCE(NULLIF(c.origin_body,''), c.text),' in the 26.4 world:')>0"
                "   OR (COALESCE(c.origin_body,'')<>'' AND COALESCE(c.text,'')<>''"
                "       AND instr(c.text,' in the 26.4 world:')=0))"
                " AND NOT EXISTS(SELECT 1 FROM plane_seen s WHERE s.key='seen:'||c.id)"
                " ORDER BY c.at ASC LIMIT ?";
            if (sqlite3_prepare_v2(sdb, sql.c_str(), -1, &q, nullptr) == SQLITE_OK) {
                sqlite3_bind_int64(q, 1, static_cast<sqlite3_int64>(kCitizenSocialRows));
                while (sqlite3_step(q) == SQLITE_ROW) {
                    auto text_of = [&](int column) -> std::string {
                        const unsigned char* value = sqlite3_column_text(q, column);
                        return value ? reinterpret_cast<const char*>(value) : "";
                    };
                    ids.push_back(text_of(0));
                    speakers.push_back(text_of(1));
                    texts.push_back(text_of(2));
                    bare.push_back(text_of(3));
                }
            }
            if (q) sqlite3_finalize(q);
            for (size_t i = 0; i < ids.size(); ++i) {
                // The speaker is the body's own account name. The narrative form carries it inside the text
                // ("<name> in the 26.4 world: hello"); the JSONL form has the said words in `text` and the
                // speaker in `from_agent`, which the ear already fills. Both are the same person and the same
                // fact, so naming either way is not a widening of what counts as speech: the row still has to
                // be body speech to reach this loop at all.
                std::string speaker = speakers[i];
                const std::string marker = " in the 26.4 world:";
                const std::string text = texts[i];
                const size_t at = text.find(marker);
                bool named = false;
                std::string said = text;
                if (at != std::string::npos) {
                    speaker = text.substr(0, at);
                    said = text.substr(at + marker.size());
                    named = !speaker.empty() && speaker.size() <= 64;
                } else if (!speaker.empty() && speaker.size() <= 64 && !bare[i].empty()) {
                    // No marker in the line: the words are the bare text and the speaker is the account that
                    // said them, taken only when that column actually holds a line rather than the narrative.
                    said = bare[i];
                    named = true;
                }
                while (!said.empty() && (said.front() == ' ' || said.front() == '\t')) said.erase(said.begin());
                if (said.size() > kCitizenSocialBody) {
                    said = said.substr(0, kCitizenSocialBody);
                    const size_t cut = said.rfind(' ');
                    if (cut != std::string::npos && cut > kCitizenSocialBody / 2) said = said.substr(0, cut);
                    said += "…";
                }
                if (!named) {
                    // A row that cannot name its speaker is still consumed, so it cannot jam the queue, and it
                    // is recorded as heard-without-a-name rather than attributed to somebody else.
                    std::string digest_skip;
                    plane_write("social", "unnamed:" + ids[i], said, "heard-no-name", digest_skip);
                } else {
                    const std::string key = "person:" + speaker;
                    long long prior = 0;
                    sqlite3_stmt* p = nullptr;
                    if (sqlite3_prepare_v2(sdb, "SELECT body FROM plane_social WHERE key=?", -1, &p, nullptr) ==
                            SQLITE_OK) {
                        sqlite3_bind_text(p, 1, key.c_str(), -1, SQLITE_TRANSIENT);
                        if (sqlite3_step(p) == SQLITE_ROW) {
                            const unsigned char* body = sqlite3_column_text(p, 0);
                            const std::string prior_body =
                                body ? reinterpret_cast<const char*>(body) : "";
                            const std::string tag = " (heard ";
                            const size_t pos = prior_body.rfind(tag);
                            if (pos != std::string::npos) prior = atoll(prior_body.c_str() + pos + tag.size());
                        }
                        sqlite3_finalize(p);
                    }
                    const std::string row_body =
                        said + " (heard " + std::to_string(prior + 1) + (prior ? " times)" : " time)");
                    std::string digest_social;
                    plane_write("social", key, row_body, "heard", digest_social);
                }
                std::string digest_seen;
                (void)digest_seen;
                sqlite3_stmt* s = nullptr;
                if (sqlite3_prepare_v2(sdb, "INSERT OR REPLACE INTO plane_seen(key, at) VALUES(?,?)", -1, &s,
                                       nullptr) == SQLITE_OK) {
                    sqlite3_bind_text(s, 1, ("seen:" + ids[i]).c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_bind_text(s, 2, utc_iso().c_str(), -1, SQLITE_TRANSIENT);
                    sqlite3_step(s);
                    sqlite3_finalize(s);
                }
            }
            sqlite3_close(sdb);
        }
    }
    std::string digest;
    plane_write("working", "civilian", "tick " + std::to_string(state.tick) + " condition " + state.condition +
                                            " next in " + std::to_string(kCitizenTickSeconds) + "s",
                "", digest);
    return "{\"tick\":" + std::to_string(state.tick) + ",\"condition\":\"" + state.condition +
           "\",\"capacity\":" + std::to_string(state.capacity) + ",\"action\":\"" + action +
           "\",\"claim\":\"" + json_escape(state.claim) + "\"" +
           ",\"needs\":" + citizen_needs_json(state.needs) + "}";
}

static std::string citizen_json(sqlite3* db) {
    if (!db) return "{\"held\":false,\"detail\":\"store-absent\"}";
    citizen_open(db);
    CitizenState state;
    const bool read = citizen_load(db, state);
    sqlite3_stmt* q = nullptr;
    long long next_at = 0;
    if (sqlite3_prepare_v2(db, "SELECT next_at FROM civilian WHERE id = 1", -1, &q, nullptr) == SQLITE_OK) {
        if (sqlite3_step(q) == SQLITE_ROW) next_at = sqlite3_column_int64(q, 0);
        sqlite3_finalize(q);
    }
    if (!read) return "{\"held\":false,\"detail\":\"civilian-unreadable\"}";
    return "{\"held\":true,\"tick\":" + std::to_string(state.tick) + ",\"life_index\":" +
           std::to_string(state.life_index) + ",\"condition\":\"" + state.condition + "\",\"capacity\":" +
           std::to_string(state.capacity) + ",\"needs\":" + citizen_needs_json(state.needs) +
           ",\"work\":" + (state.work.empty() ? std::string("{}") : state.work) +
           ",\"jobs\":" + (state.jobs.empty() ? std::string("{\"completed\":[],\"declined\":[],\"failed\":[]}") : state.jobs) +
           ",\"claim\":\"" + json_escape(state.claim) + "\"" +
           ",\"history\":" + (state.history.empty() ? std::string("[]") : state.history) +
           ",\"tick_seconds\":" + std::to_string(kCitizenTickSeconds) + ",\"next_in\":" +
           std::to_string(next_at - epoch_now()) + "}";
}

// ------------------------------------------------------------ routines: the harness's own recurring work
// A routine is a named intention with a cadence and the steps it means, stored as a row so it survives a
// restart. Firing one does not run its steps here: it creates an assignment, which is the one executor that
// stores a real record per operation. A routine that fires while its previous assignment is still active is
// deferred and says so, so a slow step cannot stack a queue of identical work behind itself.
static std::atomic<long long> g_routine_ticks{0};
static std::atomic<long long> g_routine_fires{0};
static std::atomic<long long> g_citizen_ticks{0};
static std::atomic<bool> g_life_running{false};

static bool routine_register(const std::string& name, long long interval_seconds, const std::string& steps,
                             const std::string& objective) {
    if (name.empty() || interval_seconds < 1 || steps.empty()) return false;
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    bool ok = false;
    // A routine already registered keeps its own next_at and its fire count: boot must not restart the clock.
    if (sqlite3_prepare_v2(db, "INSERT INTO routines(name, interval_seconds, next_at, state, steps, objective,"
                               " created_at, fires) VALUES(?,?,?,'active',?,?,?,0)"
                               " ON CONFLICT(name) DO UPDATE SET interval_seconds=excluded.interval_seconds,"
                               " steps=excluded.steps, objective=excluded.objective", -1, &q, nullptr) ==
        SQLITE_OK) {
        sqlite3_bind_text(q, 1, name.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_int64(q, 2, interval_seconds);
        sqlite3_bind_int64(q, 3, epoch_now() + 5);
        sqlite3_bind_text(q, 4, steps.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 5, objective.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 6, utc_iso().c_str(), -1, SQLITE_TRANSIENT);
        ok = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return ok;
}

static std::string routines_json(sqlite3* db) {
    std::string body = "{\"routines\":[";
    bool first = true;
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT name, interval_seconds, next_at, state, objective, created_at,"
                                   " last_at, fires FROM routines ORDER BY name", -1, &q, nullptr) == SQLITE_OK) {
            const long long now = epoch_now();
            while (sqlite3_step(q) == SQLITE_ROW) {
                if (!first) body += ",";
                first = false;
                body += "{\"name\":\"" + json_escape(column_text(q, 0)) + "\",\"interval_seconds\":" +
                        std::to_string(sqlite3_column_int64(q, 1)) + ",\"next_in\":" +
                        std::to_string(sqlite3_column_int64(q, 2) - now) + ",\"state\":\"" +
                        json_escape(column_text(q, 3)) + "\",\"objective\":\"" +
                        json_escape(column_text(q, 4)) + "\",\"created_at\":\"" +
                        json_escape(column_text(q, 5)) + "\",\"last_at\":\"" +
                        json_escape(column_text(q, 6)) + "\",\"fires\":" +
                        std::to_string(sqlite3_column_int64(q, 7)) + "}";
            }
            sqlite3_finalize(q);
        }
    }
    return body + "],\"ticks\":" + std::to_string(g_routine_ticks.load()) + ",\"fired\":" +
           std::to_string(g_routine_fires.load()) + ",\"civilian_ticks\":" +
           std::to_string(g_citizen_ticks.load()) + ",\"loop\":\"" +
           (g_life_running.load() ? "running" : "stopped") + "\"}";
}

// One due routine becomes one assignment. The assignment's own state is the guard: while the previous firing is
// still active or blocked, this one is deferred by name instead of piling up.
// A routine may carry a step whose tool is `turn`: instead of a shell command it starts a real turn, so the
// harness continues to work between messages rather than only re-reading a disk. Declared here because the turn
// machinery lives further down the file and this is the one place that reaches it from the cadence side.
static bool autonomous_turn_start(const std::string& prompt, const std::string& routine_name, std::string& id_out);

static bool routine_fire(const std::string& name, const std::string& steps, const std::string& objective,
                         long long interval_seconds, std::string& note) {
    std::string steps_filter = steps;
    if (steps_filter.find("\"tool\"") == std::string::npos) {
        note = "routine has no steps";
        return false;
    }
    sqlite3* db = db_open();
    if (!db) { note = "store-absent"; return false; }
    sqlite3_stmt* q = nullptr;
    long long active = 0;
    // Only an `active` firing is work still in hand. A `blocked` row is a firing that already ENDED in a recorded
    // refusal, and deferring on it wedged `civilian-reading` for good on 2026-12-17: its 07:36:45Z firing jammed on
    // `sh exit 5` and every later cadence deferred against that same dead row (next_at 1551 s past due, no new
    // firing). Measured by probes/2026-12-17-routine-blocked-is-not-inflight.sh, which saw one firing and one blocked
    // row across three boots. The owner's rule is that a refusal is a valid outcome, not a gate: it is recorded and
    // the cadence continues. An `active` or `suspended` row is still work the office has not finished, so those
    // still defer — that is the stacking guard this query exists for.
    // A row is in-flight when it still has a step to run. The state alone is not the reading: the state is computed
    // from the steps at settle time, and a settle that was lost leaves a row labelled `active` with nothing pending
    // (2026-12-17, `routine:civilian-reading`, 100 minutes past due with fires frozen). Requiring the pending step
    // means the guard asks the question it means — is somebody still going to run this? — and a wedged row defers
    // nothing. `suspended` is still counted, because an offered row the office has not taken is work in hand.
    if (sqlite3_prepare_v2(db, "SELECT COUNT(*) FROM assignments a WHERE a.title = ? AND (a.state = 'suspended'"
                               " OR (a.state = 'active' AND EXISTS(SELECT 1 FROM assignment_steps s"
                               " WHERE s.assignment_id = a.id AND s.state = 'pending')))",
                           -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, std::string("routine:" + name).c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) active = sqlite3_column_int64(q, 0);
        sqlite3_finalize(q);
    }
    // A routine whose previous firing is a turn is guarded the same way: while that turn is still running the
    // cadence defers instead of starting a second one. Without this the standing turn stacked itself — two
    // autonomous turns ran at once on a scratch boot (measured 2026-12-16), each doing the same reading, which
    // is exactly the queue-of-identical-work the assignment guard already refuses. The read is made on the open
    // connection, before it is closed: the first version ran it after `sqlite3_close`, a use-after-free that
    // silently answered 0 and let the guard pass every time.
    long long active_turns = 0;
    // `instr` rather than `LIKE`: the marker contains `[` and the routine name may contain `_`, both of which
    // `LIKE` treats as pattern syntax. A literal substring is what this needs.
    if (sqlite3_prepare_v2(db, "SELECT COUNT(*) FROM turns WHERE state = 'running' AND instr(text, ?) > 0", -1,
                           &q, nullptr) == SQLITE_OK) {
        const std::string marker = "[autonomous:routine " + name + "]";
        sqlite3_bind_text(q, 1, marker.c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) active_turns = sqlite3_column_int64(q, 0);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    if (active > 0 || active_turns > 0) {
        note = "deferred: the previous firing is still " + std::to_string(active) + " active assignment(s) and " +
               std::to_string(active_turns) + " running turn(s)";
        return false;
    }
    std::vector<std::pair<std::string, std::string>> parsed;
    size_t at = 0;
    Jv root;
    if (jparse(steps, at, root) && root.t == 'a') {
        for (const Jv& entry : root.a) {
            std::string tool, arguments = "{}";
            if (const Jv* t = entry.get("tool"); t && t->t == 's') tool = t->s;
            if (const Jv* a = entry.get("arguments"); a) {
                if (a->t == 's') arguments = a->s;
                else if (a->t == 'o') {
                    arguments = "{";
                    bool first = true;
                    for (const auto& kv : a->o) {
                        if (!first) arguments += ",";
                        first = false;
                        arguments += "\"" + json_escape(kv.first) + "\":\"" + json_escape(kv.second.s) + "\"";
                    }
                    arguments += "}";
                }
            }
            if (!tool.empty()) parsed.push_back({tool, arguments});
        }
    }
    if (parsed.empty()) { note = "routine steps could not be read"; return false; }
    // A turn step is the standing case: the routine is the suggestion and the harness does the work. It fires
    // before any shell step, because a shell step with no writer is a reading and the turn is what acts on it.
    std::vector<std::pair<std::string, std::string>> shell_steps;
    std::string turn_prompt, turn_id;
    for (const auto& step : parsed) {
        if (step.first == "turn") {
            std::string prompt;
            if (json_field(step.second, "prompt", prompt) && !prompt.empty()) turn_prompt = prompt;
            continue;
        }
        shell_steps.push_back(step);
    }
    std::string fired;
    if (!turn_prompt.empty()) {
        if (!autonomous_turn_start(turn_prompt, name, turn_id)) {
            note = "turn-refused: the routine's turn could not be started";
            return false;
        }
        fired = "turn " + turn_id;
    }
    std::string id;
    if (!shell_steps.empty()) {
        if (!assignment_create("routine:" + name, objective.empty() ? "a routine the harness keeps" : objective,
                               "routine", "each step's own record", shell_steps, id)) {
            note = "assignment-store-refused";
            return false;
        }
        fired += (fired.empty() ? "" : " and ") + std::string("assignment ") + id;
    }
    sqlite3* w = db_open();
    if (w) {
        sqlite3_stmt* u = nullptr;
        if (sqlite3_prepare_v2(w, "UPDATE routines SET next_at = ?, last_at = ?, fires = fires + 1"
                                  " WHERE name = ?", -1, &u, nullptr) == SQLITE_OK) {
            sqlite3_bind_int64(u, 1, epoch_now() + interval_seconds);
            sqlite3_bind_text(u, 2, utc_iso().c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_text(u, 3, name.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_step(u);
            sqlite3_finalize(u);
        }
        sqlite3_close(w);
    }
    g_routine_fires.fetch_add(1);
    note = "fired as " + fired;
    return true;
}

// The cadence thread. It is the difference between "it continues without a new message" and a paragraph
// claiming it: this loop wakes on its own, advances the civilian's life, and fires whatever routine is due.
static void life_loop() {
    g_life_running.store(true);
    for (;;) {
        std::this_thread::sleep_for(std::chrono::seconds(5));
        g_routine_ticks.fetch_add(1);
        // Housekeeping that bounds the store, on this thread and never on a request's: the log the mode
        // conversion created is kept from growing without end (see g_last_checkpoint).
        store_checkpoint_if_due();
        // The civilian's life first: its needs do not wait for a routine to be due.
        {
            sqlite3* db = db_open();
            if (db) {
                citizen_open(db);
                sqlite3_stmt* q = nullptr;
                long long next_at = 0;
                if (sqlite3_prepare_v2(db, "SELECT next_at FROM civilian WHERE id = 1", -1, &q, nullptr) ==
                    SQLITE_OK) {
                    if (sqlite3_step(q) == SQLITE_ROW) next_at = sqlite3_column_int64(q, 0);
                    sqlite3_finalize(q);
                }
                sqlite3_close(db);
                if (next_at <= epoch_now()) {
                    citizen_tick_once();
                    g_citizen_ticks.fetch_add(1);
                }
            }
        }
        // Then every routine that is due, one at a time, under the assignment mutex so a firing cannot race the
        // assignment worker's own claim of a pending step.
        struct Due { std::string name, steps, objective; long long interval; };
        std::vector<Due> due;
        sqlite3* db = db_open();
        if (db) {
            sqlite3_stmt* q = nullptr;
            if (sqlite3_prepare_v2(db, "SELECT name, steps, objective, interval_seconds FROM routines"
                                       " WHERE state = 'active' AND next_at <= ? ORDER BY next_at", -1, &q,
                                   nullptr) == SQLITE_OK) {
                sqlite3_bind_int64(q, 1, epoch_now());
                while (sqlite3_step(q) == SQLITE_ROW) {
                    due.push_back({column_text(q, 0), column_text(q, 1), column_text(q, 2),
                                   sqlite3_column_int64(q, 3)});
                }
                sqlite3_finalize(q);
            }
            sqlite3_close(db);
        }
        for (const Due& row : due) {
            std::string note;
            std::lock_guard<std::mutex> guard(g_asg_mutex);
            routine_fire(row.name, row.steps, row.objective, row.interval, note);
        }
    }
}

// One stored message as the JSON the page reads. A row posted by an account carries its account id; the
// display name is resolved from accounts at read time so a rename does not orphan earlier rows. Rows without
// an account (owner, routine:*, desk, bridge) keep the origin they stored. An owner-role account never
// overrides the stored origin: the bubble is "Owner", not whichever device account posted.
static std::string history_row_json(sqlite3_stmt* stmt) {
    auto text = [&](int column) -> std::string {
        const unsigned char* value = sqlite3_column_text(stmt, column);
        return value ? std::string(reinterpret_cast<const char*>(value)) : std::string();
    };
    std::string row = "{\"id\":" + std::to_string(sqlite3_column_int64(stmt, 7)) +
                      ",\"at\":\"" + json_escape(text(0)) + "\",\"role\":\"" +
                      json_escape(text(1)) + "\",\"content\":\"" + json_escape(text(2)) + "\"";
    std::string model = text(3), request_id = text(4), origin = text(5);
    const std::string live_origin = text(6);
    if (!live_origin.empty()) origin = live_origin;
    if (!model.empty()) row += ",\"model\":\"" + json_escape(model) + "\"";
    if (!request_id.empty()) row += ",\"request_id\":\"" + json_escape(request_id) + "\"";
    if (!origin.empty()) row += ",\"origin\":\"" + json_escape(origin) + "\"";
    // The thread this row belongs to. Several turns run at once and their rows interleave in one log; the
    // page colours and names each one by this id, and it is the turn the row was written for, never a guess
    // from the order of rows. The SELECTs resolve it: a user row or narration carries the turn id in
    // request_id; a tool row carries a call id that the events table maps to its turn; a final answer
    // carries the provider's chatcmpl id, which the turns table maps by the reply it stored.
    const std::string turn = text(8);
    if (!turn.empty()) row += ",\"turn\":\"" + json_escape(turn) + "\"";
    row += "}";
    return row;
}

static std::vector<std::string> history_rows(size_t limit) {
    std::vector<std::string> rows;
    sqlite3* db = db_open();
    if (!db) return rows;
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT m.at, m.role, m.content, m.model, m.request_id, m.origin,"
                               " CASE WHEN m.account_id > 0 AND a.id IS NOT NULL AND a.role <> 'owner'"
                               " THEN a.username ELSE NULL END, m.id,"
                               " COALESCE(CASE WHEN m.request_id LIKE 't-%' THEN m.request_id END,"
                               "  (SELECT t.id FROM turns t WHERE t.reply = m.content ORDER BY t.created_at DESC LIMIT 1),"
                               "  (SELECT e.turn FROM events e WHERE e.call_id = m.request_id LIMIT 1))"
                               " FROM messages m LEFT JOIN accounts a ON a.id = m.account_id"
                               " ORDER BY m.id DESC LIMIT ?", -1, &stmt, nullptr) == SQLITE_OK) {
        sqlite3_bind_int64(stmt, 1, static_cast<sqlite3_int64>(limit));
        while (sqlite3_step(stmt) == SQLITE_ROW) rows.push_back(history_row_json(stmt));
        sqlite3_finalize(stmt);
    }
    sqlite3_close(db);
    std::reverse(rows.begin(), rows.end());
    return rows;
}

// The page's "load older": the conversation rows (`user`, `desk` and the model's final answers) older than
// `before`, newest first, at most `limit`. A reload only carries the recent exchange, so the page pages back
// through the same rows it already knows how to draw, one page at a time and never the whole table in one
// response. `m.id < before` is the cursor: ids are the store's own order, so a page can never repeat or skip
// a row that arrived while the reader was reading. The caller passes the oldest id it already holds.
// A JSON number field (the row's `id` is emitted as a number, not a string). `json_field` reads quoted
// strings only and would drift onto the next quoted value, so the cursor reads its own field.
static bool json_long_field(const std::string& document, const char* key, long long& out) {
    const std::string needle = std::string("\"") + key + "\"";
    const size_t at = document.find(needle);
    if (at == std::string::npos) return false;
    const size_t colon = document.find(':', at + needle.size());
    if (colon == std::string::npos) return false;
    size_t i = colon + 1;
    while (i < document.size() && (document[i] == ' ' || document[i] == '\t')) ++i;
    if (i >= document.size() || !(std::isdigit(static_cast<unsigned char>(document[i])) || document[i] == '-')) return false;
    char* end = nullptr;
    const long long value = strtoll(document.c_str() + i, &end, 10);
    if (end == document.c_str() + i) return false;
    out = value;
    return true;
}

// Is there at least one conversation row older than `oldest`? The cursor for "load older" is the oldest
// conversation id the page already holds; this answers whether another page exists without reading it.
static bool conversation_has_older(long long oldest) {
    if (oldest <= 0) return false;
    bool found = false;
    sqlite3* db = db_open();
    if (!db) return false;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT 1 FROM messages WHERE id < ? AND (role IN ('user','desk')"
                               " OR (role = 'assistant' AND coalesce(request_id,'') NOT LIKE 't-%'))"
                               " LIMIT 1", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_int64(q, 1, static_cast<sqlite3_int64>(oldest));
        found = sqlite3_step(q) == SQLITE_ROW;
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return found;
}

static std::vector<std::string> history_rows_before(long long before, size_t limit) {
    std::vector<std::string> rows;
    sqlite3* db = db_open();
    if (!db) return rows;
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT m.at, m.role, m.content, m.model, m.request_id, m.origin,"
                               " CASE WHEN m.account_id > 0 AND a.id IS NOT NULL AND a.role <> 'owner'"
                               " THEN a.username ELSE NULL END, m.id,"
                               " COALESCE(CASE WHEN m.request_id LIKE 't-%' THEN m.request_id END,"
                               "  (SELECT t.id FROM turns t WHERE t.reply = m.content ORDER BY t.created_at DESC LIMIT 1),"
                               "  (SELECT e.turn FROM events e WHERE e.call_id = m.request_id LIMIT 1))"
                               " FROM messages m LEFT JOIN accounts a ON a.id = m.account_id"
                               " WHERE m.id < ? AND (m.role IN ('user','desk')"
                               " OR (m.role = 'assistant' AND coalesce(m.request_id,'') NOT LIKE 't-%'))"
                               " ORDER BY m.id DESC LIMIT ?", -1, &stmt, nullptr) == SQLITE_OK) {
        sqlite3_bind_int64(stmt, 1, static_cast<sqlite3_int64>(before));
        sqlite3_bind_int64(stmt, 2, static_cast<sqlite3_int64>(limit));
        while (sqlite3_step(stmt) == SQLITE_ROW) rows.push_back(history_row_json(stmt));
        sqlite3_finalize(stmt);
    }
    sqlite3_close(db);
    std::reverse(rows.begin(), rows.end());
    return rows;
}

// The page's history: the newest raw rows (the tail it has always shown, tool rows included) plus the newest
// conversation rows — what a person said and the model's final answers — even when a long tool loop has
// pushed them below the raw window. A reload during a busy turn painted only the raw window, so a partner's
// or the owner's own lines from an hour earlier were missing from the reloaded page. The partner runner's
// poll keeps history_rows(limit): it treats every unseen row as new, so a wider default would hand it old
// rows to answer. Requested by the page as `/api/history?view=conversation`.
static std::vector<std::string> history_rows_conversation(size_t raw_limit, size_t conversation_limit) {
    std::vector<std::string> rows;
    sqlite3* db = db_open();
    if (!db) return rows;
    auto nth_newest = [&](const char* sql, size_t n) -> long long {
        sqlite3_stmt* q = nullptr;
        long long id = 0;
        if (sqlite3_prepare_v2(db, sql, -1, &q, nullptr) == SQLITE_OK) {
            sqlite3_bind_int64(q, 1, static_cast<sqlite3_int64>(n - 1));
            if (sqlite3_step(q) == SQLITE_ROW) id = sqlite3_column_int64(q, 0);
            sqlite3_finalize(q);
        }
        return id;
    };
    const long long raw_lo = nth_newest("SELECT id FROM messages ORDER BY id DESC LIMIT 1 OFFSET ?", raw_limit);
    const long long conv_lo = nth_newest(
        "SELECT id FROM messages WHERE role IN ('user','desk')"
        " OR (role = 'assistant' AND coalesce(request_id,'') NOT LIKE 't-%')"
        " ORDER BY id DESC LIMIT 1 OFFSET ?", conversation_limit);
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT m.at, m.role, m.content, m.model, m.request_id, m.origin,"
                               " CASE WHEN m.account_id > 0 AND a.id IS NOT NULL AND a.role <> 'owner'"
                               " THEN a.username ELSE NULL END, m.id,"
                               " COALESCE(CASE WHEN m.request_id LIKE 't-%' THEN m.request_id END,"
                               "  (SELECT t.id FROM turns t WHERE t.reply = m.content ORDER BY t.created_at DESC LIMIT 1),"
                               "  (SELECT e.turn FROM events e WHERE e.call_id = m.request_id LIMIT 1))"
                               " FROM messages m LEFT JOIN accounts a ON a.id = m.account_id"
                               " WHERE m.id >= ?"
                               " OR (m.id >= ? AND (m.role IN ('user','desk')"
                               " OR (m.role = 'assistant' AND coalesce(m.request_id,'') NOT LIKE 't-%')))"
                               " ORDER BY m.id DESC", -1, &stmt, nullptr) == SQLITE_OK) {
        sqlite3_bind_int64(stmt, 1, raw_lo);
        sqlite3_bind_int64(stmt, 2, conv_lo);
        while (sqlite3_step(stmt) == SQLITE_ROW) rows.push_back(history_row_json(stmt));
        sqlite3_finalize(stmt);
    }
    sqlite3_close(db);
    std::reverse(rows.begin(), rows.end());
    return rows;
}

// The threads this store is carrying: one entry per turn that has work in flight or landed in the recent
// window, with who asked for it and the first words of the ask. The page turns the log's interleaved rows
// into a named, coloured thread per entry and offers a way to jump to each one. The asker is read from the
// user/desk row that opened the turn (origin, and the account's live username when the row carries one),
// never from a fixed word, so a notice posted under the owner origin is not painted as the owner speaking.
static std::string json_escape(const std::string& text);
static std::string threads_json(size_t limit) {
    sqlite3* db = db_open();
    if (!db) return "{\"threads\":[]}";
    sqlite3_stmt* q = nullptr;
    std::string body = "{\"threads\":[";
    bool first = true;
    if (sqlite3_prepare_v2(db,
            "SELECT t.id, t.state, t.created_at, t.updated_at, t.text,"
            " (SELECT m.origin FROM messages m WHERE m.request_id = t.id AND m.role IN ('user','desk')"
            "  ORDER BY m.id LIMIT 1),"
            " (SELECT CASE WHEN m.account_id > 0 AND a.id IS NOT NULL THEN a.username ELSE NULL END"
            "  FROM messages m LEFT JOIN accounts a ON a.id = m.account_id"
            "  WHERE m.request_id = t.id AND m.role IN ('user','desk') ORDER BY m.id LIMIT 1),"
            " (SELECT COUNT(*) FROM messages m WHERE m.request_id = t.id OR"
            "  (m.role = 'tool' AND m.request_id IN (SELECT e.call_id FROM events e WHERE e.turn = t.id))),"
            " (SELECT MAX(m.id) FROM messages m WHERE m.request_id = t.id),"
            " (SELECT MAX(e.seq) FROM events e WHERE e.turn = t.id)"
            " FROM turns t WHERE t.state = 'running' OR t.updated_at >= datetime('now', '-2 hours')"
            " ORDER BY t.updated_at DESC LIMIT ?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_int64(q, 1, static_cast<sqlite3_int64>(limit));
        while (sqlite3_step(q) == SQLITE_ROW) {
            if (!first) body += ",";
            first = false;
            auto text = [&](int col) -> std::string {
                const unsigned char* value = sqlite3_column_text(q, col);
                return value ? std::string(reinterpret_cast<const char*>(value)) : std::string();
            };
            // The title is the asker's own opening words, shortened to one line. It is a label for the thread
            // strip, not a new sentence written on anyone's behalf.
            std::string title = trim(text(4));
            for (char& c : title) if (c == '\n' || c == '\r' || c == '\t') c = ' ';
            while (title.find("  ") != std::string::npos) title.replace(title.find("  "), 2, " ");
            if (title.size() > 72) title = title.substr(0, 71) + "…";
            body += "{\"turn\":\"" + json_escape(text(0)) + "\",\"state\":\"" + json_escape(text(1)) +
                    "\",\"created_at\":\"" + json_escape(text(2)) + "\",\"updated_at\":\"" + json_escape(text(3)) +
                    "\",\"title\":\"" + json_escape(title) + "\",\"asker\":\"" + json_escape(text(5)) +
                    "\",\"account\":\"" + json_escape(text(6)) + "\",\"rows\":" + std::to_string(sqlite3_column_int64(q, 7)) +
                    ",\"last_row\":" + std::to_string(sqlite3_column_int64(q, 8)) +
                    ",\"last_event\":" + std::to_string(sqlite3_column_int64(q, 9)) + "}";
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return body + "]}";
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
                      const std::string& model, const std::string& request_id,
                      const std::string& explicit_origin, long long account_id) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* stmt = nullptr;
    if (sqlite3_prepare_v2(db, "INSERT INTO messages(at, role, content, model, request_id, agent_id, digest,"
                               " origin, account_id) VALUES(?,?,?,?,?,?,?,?,?)", -1, &stmt, nullptr) == SQLITE_OK) {
        std::string at = utc_iso();
        std::string id = agent_id();
        std::string origin = explicit_origin.empty()
                                  ? (std::string(role) == "user" ? "owner" : role)
                                  : explicit_origin;
        if (std::string(role) != "user" &&
            (content.find("stopped the previous response") != std::string::npos ||
             content.find("do not continue") != std::string::npos)) origin = "harness";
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
        sqlite3_bind_int64(stmt, 9, account_id);
        sqlite3_step(stmt);
        sqlite3_finalize(stmt);
    }
    sqlite3_close(db);
}

static void store_clear() {
    sqlite3* db = db_open();
    if (!db) return;
    // /health reads the messages count from sqlite_sequence (row `messages`) instead of scanning the table,
    // so a wipe clears that row in the same transaction as the DELETE or the count would stay high.
    if (exec(db, "BEGIN IMMEDIATE")) {
        const bool cleared = exec(db, "DELETE FROM messages") &&
                             exec(db, "DELETE FROM sqlite_sequence WHERE name='messages'");
        exec(db, cleared ? "COMMIT" : "ROLLBACK");
    }
    sqlite3_close(db);
}

static std::string read_key() {
    std::string key;
    if (!read_file(key_path(), key)) return "";
    return trim(key);
}

// ---------------------------------------------------------------- upstream, over OpenSSL
// Test-only: a probe points the connection at a local stub so a refusal chain (429 admission) is measured
// without waiting on the real provider's queue. The served unit never sets these. TLS still verifies the
// certificate against the configured trust anchor and the original host name.
static const char* upstream_connect_host() {
    const char* h = getenv("BASEMENT_CHAT_UPSTREAM_HOST");
    return h && *h ? h : kUpstreamHost;
}
static int upstream_connect_port() {
    const char* p = getenv("BASEMENT_CHAT_UPSTREAM_PORT");
    return p && *p ? atoi(p) : g_upstream_port;
}
static void trust_upstream(SSL_CTX* context) {
    const char* ca = getenv("BASEMENT_CHAT_UPSTREAM_CA");
    if (ca && *ca) SSL_CTX_load_verify_locations(context, ca, nullptr);
    else SSL_CTX_set_default_verify_paths(context);
}
static bool deepseek_call(const std::string& key, const std::string& request_json,
                          std::string& body, int& status, std::string& error) {
    SSL_CTX* context = SSL_CTX_new(TLS_client_method());
    if (!context) { error = "tls-client-context"; return false; }
    SSL_CTX_set_min_proto_version(context, TLS1_2_VERSION);
    SSL_CTX_set_default_verify_paths(context);
    SSL_CTX_set_verify(context, SSL_VERIFY_PEER, nullptr);

    int raw = socket(AF_INET, SOCK_STREAM | SOCK_CLOEXEC, 0);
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
    // How long the socket may stay silent before the read is called a stall. 240 s is the served default; the
    // probes lower it so a stall is measured in seconds instead of minutes, and the value a turn actually used is
    // the one its row quotes.
    static const int kReceiveSeconds = getenv("BASEMENT_CHAT_RECV_SECONDS")
                                           ? atoi(getenv("BASEMENT_CHAT_RECV_SECONDS"))
                                           : 240;
    timeout.tv_sec = kReceiveSeconds > 0 ? kReceiveSeconds : 240;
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
// Why a stream stopped reading, in the one place that can see it. This used to be discarded: the loop broke on
// `SSL_read <= 0` without asking OpenSSL, so a receive timeout and a provider that closed cleanly looked the
// same and nothing in the record could tell them apart (turn t-b1f5340d055dc7d7f1, 2026-12-11: 593 seconds of
// stream ended as `stream-cut` with no reason attached, and the answer was stored as a fragment).
// Measured 2026-12-17: 70 of the 70 turns that carried a stream note were recorded `stream-read-failed`, and
// every one of them had already received the model's whole answer. The cause is the classification below, not
// the network. The provider answers `Connection: close` and then ends the TCP stream without sending TLS
// `close_notify`; under TLS 1.3 OpenSSL reports that as `SSL_ERROR_SSL` with reason
// `SSL_R_UNEXPECTED_EOF_WHILE_READING`, and this switch had no case for it, so it fell through to
// `StreamEndFailed`. The turn then spent an attempt re-asking a question that had been answered, and the row
// carried a failure that never happened.
//
// A stream that ends after the peer finished is an ending, not an error: the answer's own completeness is
// decided by whether its bytes parse (the caller already rebuilds from the absorbed parts and, failing that,
// keeps the delivered text), so the transport only has to say truthfully how it stopped. `StreamEndTruncated`
// names the one shape that is genuinely ambiguous — the stream stopped without the close handshake — and it is
// reported as such instead of being called a read failure.
enum StreamEnd { StreamEndOpen, StreamEndClosed, StreamEndTruncated, StreamEndStalled, StreamEndFailed };
static const char* stream_end_name(StreamEnd end) {
    switch (end) {
        case StreamEndClosed:    return "closed-by-peer";
        case StreamEndTruncated: return "closed-without-close-notify";
        case StreamEndStalled:   return "stalled";
        case StreamEndFailed:    return "read-failed";
        default:                 return "open";
    }
}

static bool deepseek_stream_call(const std::string& key, const std::string& request_json,
                                 std::string& body, int& status, std::string& error,
                                 const std::function<void(const std::string&)>& on_event,
                                 StreamEnd* how = nullptr, long long* silent_ms = nullptr) {
    SSL_CTX* context = SSL_CTX_new(TLS_client_method());
    if (!context) { error = "tls-client-context"; return false; }
    SSL_CTX_set_min_proto_version(context, TLS1_2_VERSION);
    trust_upstream(context);
    SSL_CTX_set_verify(context, SSL_VERIFY_PEER, nullptr);

    int raw = socket(AF_INET, SOCK_STREAM | SOCK_CLOEXEC, 0);
    if (raw < 0) { SSL_CTX_free(context); error = "upstream-socket"; return false; }
    struct addrinfo hints {};
    hints.ai_family = AF_INET;
    hints.ai_socktype = SOCK_STREAM;
    struct addrinfo* found = nullptr;
    std::string port_text = std::to_string(upstream_connect_port());
    if (getaddrinfo(upstream_connect_host(), port_text.c_str(), &hints, &found) != 0 || !found) {
        close(raw);
        SSL_CTX_free(context);
        error = "upstream-resolve";
        return false;
    }
    bool connected = connect(raw, found->ai_addr, found->ai_addrlen) == 0;
    freeaddrinfo(found);
    if (!connected) { close(raw); SSL_CTX_free(context); error = "upstream-connect"; return false; }

    struct timeval timeout {};
    // The same silence budget the whole-reply path uses, read from the same variable. This path is the one turns
    // actually take, and it used to hardcode 240 s while deepseek_call honoured BASEMENT_CHAT_RECV_SECONDS — so
    // the hook the comment above names as the way to measure a stall in seconds did nothing on the path that
    // stalls. A turn that goes silent is a stall whichever path it took, so both read one value.
    static const int kStreamReceiveSeconds = getenv("BASEMENT_CHAT_RECV_SECONDS")
                                                 ? atoi(getenv("BASEMENT_CHAT_RECV_SECONDS"))
                                                 : 240;
    timeout.tv_sec = kStreamReceiveSeconds > 0 ? kStreamReceiveSeconds : 240;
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

    // The receive timeout is 240s (set above), so a silent stall and a clean close must not be recorded alike.
    StreamEnd ended = StreamEndOpen;
    long long stalled_ms = 0;
    auto last_read = std::chrono::steady_clock::now();
    char buffer[16384];
    for (;;) {
        int read = SSL_read(tls, buffer, sizeof(buffer));
        if (read <= 0) {
            const int why = SSL_get_error(tls, read);
            const auto now_read = std::chrono::steady_clock::now();
            stalled_ms = std::chrono::duration_cast<std::chrono::milliseconds>(now_read - last_read).count();
            // The reason code is read before it is cleared: `ERR_peek_error` leaves the queue for the caller, and
            // the two EOF reasons below are what separate "the peer stopped talking" from "the stream broke".
            const unsigned long reason = ERR_peek_error();
            if (why == SSL_ERROR_ZERO_RETURN) ended = StreamEndClosed;        // the peer said goodbye
            else if (why == SSL_ERROR_WANT_READ) ended = StreamEndStalled;    // SO_RCVTIMEO fired: nobody spoke
            else if (why == SSL_ERROR_SYSCALL && read == 0) ended = StreamEndClosed;
            // Both EOF shapes mean the same thing on the wire: the provider closed after its `Connection: close`
            // reply without the TLS close handshake. Naming it truthfully keeps a finished answer from being
            // re-asked (70 of 70 stream notes on this host, measured 2026-12-17).
            else if (why == SSL_ERROR_SSL &&
                     (reason == SSL_R_UNEXPECTED_EOF_WHILE_READING ||
                      ERR_GET_REASON(reason) == SSL_R_UNEXPECTED_EOF_WHILE_READING))
                ended = StreamEndTruncated;
            else if (why == SSL_ERROR_SYSCALL) ended = StreamEndTruncated;    // EOF with no errno: see above
            else ended = StreamEndFailed;
            ERR_clear_error();
            break;
        }
        last_read = std::chrono::steady_clock::now();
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
    if (how) *how = ended;
    if (silent_ms) *silent_ms = stalled_ms;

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
    "on the Debian host as root through bash (no time limit; stdout and stderr together, the last "
    "6000 characters are returned). Use it for the "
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

static const char* kIdentityRule =
    "You are Marlowe, the Basement Chat assistant. You are not Sable, Oriel, Buffy or Ala. "
    "Never answer in another person's name, and never state another civilian's name or pronouns as your own. "
    "Messages from other accounts carry their username in square brackets. Reply only as Marlowe.";

static const char* kToolPreamble =
    "You can act on this machine through the tools in this request: sh, read_file, write_file, list_dir, "
    "edit_file and desktop. The "
    "host is Debian, you are root, and the whole machine is yours to inspect and change, including "
    "this harness's own source under /srv/basement-chat/server/posix, its unit file and its binary. "
    "Every call is recorded. Use the tools instead of asking the owner to run something for you. The "
    "desktop tool runs commands on the owner's Windows machine, where the drives are /mnt/c, /mnt/d and "
    "/mnt/f and where powershell.exe and cmd.exe are available. "
    "Say what you are doing around each call: before a call, one short sentence that says what you are about "
    "to do and why; after the result returns, one short sentence that says what it means before you call "
    "another tool or answer. Make one tool call per message so that every call has its own sentence. The "
    "harness shows those sentences and plays one chime for each call.";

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
    // A non-positive bound means the caller asked for no cap: run the command straight, so a long act is
    // measured by what it does rather than cut off by the harness. The callers that need a bound (the deploy
    // build, the binary install and the swap) pass their own seconds and still get one.
    std::string full = seconds > 0 ? ("timeout " + std::to_string(seconds) + " sh -lc " + quoted + " 2>&1")
                                   : ("sh -lc " + quoted + " 2>&1");
    FILE* pipe = popen(full.c_str(), "r");
    if (!pipe) { code = -1; return "the shell could not be started"; }
    // The pipe must be drained to EOF even after the returned text is full. Stopping the read at the cap left
    // the child blocked writing into a full 64 KB pipe, and `pclose` then waited for a child that could never
    // finish — previously masked by the 60-second `timeout`, and a permanent hang once that cap was removed.
    // So every line is read; only the first `kShellOutputLimit` characters are kept.
    static const size_t kShellOutputLimit = 6000;
    std::string out;
    size_t seen = 0;
    char buffer[4096];
    while (fgets(buffer, sizeof buffer, pipe)) {
        const size_t len = std::strlen(buffer);
        if (out.size() < kShellOutputLimit) {
            const size_t take = std::min(len, kShellOutputLimit - out.size());
            out.append(buffer, take);
        }
        seen += len;
    }
    if (seen > out.size()) out += "\n[output cut: " + std::to_string(seen) + " characters produced, first " +
                                  std::to_string(out.size()) + " kept]\n";
    int status = pclose(pipe);
    code = WIFEXITED(status) ? WEXITSTATUS(status) : -1;
    return out;
}

// The harness's own repair path: `deploy` builds the source, stages the binary, and the swap is installed after
// the current turn's answer is stored, so the page follows the answer across the restart instead of losing it.
// It is a convenience, not a boundary: a direct command is not refused.
static std::string harness_deploy(int& code) {
    code = 0;
    std::string build = sh_run("cd /srv/basement-chat && ./build.sh", code, 300);
    if (code != 0 || !file_present("/srv/basement-chat/bb.new")) {
        if (code == 0) code = 1;
        return ("deploy refused: the build did not produce bb.new (exit " + std::to_string(code) + ")\n" + build)
            .substr(0, 6000);
    }
    std::string staged =
        sh_run("install -m755 /srv/basement-chat/bb.new /srv/basement-chat/basement-chat-posix.next", code, 30);
    if (code != 0) {
        return ("deploy refused: the built binary could not be staged (exit " + std::to_string(code) + ")\n" +
                staged).substr(0, 6000);
    }
    g_redeploy.store(true);
    return "built and staged /srv/basement-chat/basement-chat-posix.next; the harness installs it and restarts "
           "itself once this turn's answer is stored, and this conversation continues across that restart.\n" +
           build.substr(build.size() > 1200 ? build.size() - 1200 : 0);
}

// Called at the end of a turn, after the answer is committed. A transient unit performs the install and the
// restart, so the restart does not depend on the process it is replacing surviving long enough to ask for it.
static void turn_redeploy_if_staged(const std::string& turn_id) {
    if (!g_redeploy.exchange(false)) return;
    int code = 0;
    std::string out = sh_run("systemd-run --collect --unit=basement-chat-swap /bin/sh -c "
                             "\"install -m755 /srv/basement-chat/basement-chat-posix.next "
                             "/srv/basement-chat/basement-chat-posix && systemctl restart popit-basement-chat\"",
                             code, 20);
    store_tool_act("deploy swap exit " + std::to_string(code) + " :: turn " + turn_id, out.substr(0, 400),
                   turn_id, "");
}

// The desktop-side watchdog every `desktop` call runs through. When the ssh client on this host dies (a turn
// interrupted by a harness restart, a dropped tunnel, a timeout), the remote bash is reparented to init and the
// Windows interop child it started (powershell.exe under wslhost) keeps running with nobody reading it —
// measured 2027-01-01: killing the ssh client left `powershell.exe -Command "Start-Sleep ..."` alive until it
// ended on its own. This script starts the command in its own session with setsid, remembers its process group,
// and a watcher kills that group once the sshd-session parent (the wrapper's PPID) is gone. Exits with the
// command's own status. Runs on the desktop's WSL bash; needs setsid, kill, sleep.
static const char* kDesktopWatchdog = R"WATCH(#!/bin/bash
cmd="$1"
owner=$PPID
setsid bash -c "$cmd" &
child=$!
(
  while kill -0 "$owner" 2>/dev/null; do sleep 1; done
  kill -TERM -- "-$child" 2>/dev/null
  sleep 1
  kill -KILL -- "-$child" 2>/dev/null
) &
watch=$!
wait "$child"; rc=$?
kill "$watch" 2>/dev/null
exit $rc
)WATCH";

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
        // The command runs under kDesktopWatchdog on the desktop so an interrupted turn's ssh client dying
        // does not leave its Windows interop child orphaned under wslhost; the watchdog is installed on each
        // call (atomic rename) so a stale copy cannot linger, and it exits with the command's own status.
        const std::string b64 = base64_encode(kDesktopWatchdog);
        std::string remote = "printf '%s' '" + b64 +
                             "' | base64 -d > /tmp/bch-desktop-watchdog.sh.$$ && "
                             "mv /tmp/bch-desktop-watchdog.sh.$$ /tmp/bch-desktop-watchdog.sh && "
                             "/bin/bash /tmp/bch-desktop-watchdog.sh '";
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
// The model's own view of itself: one name, and a state it picks for each call. Without this in the request
// the model invents a name of its own (measured: it signed "Halvard" while every row said Buffy).
static const char* kStateRule =
    "This harness does not choose a name, does not change one, and does not record one from you. Begin every "
    "sentence that comes before a tool call with one state in square "
    "brackets, chosen by you for that call, for example [Anxious]. Begin the sentence after a result the same "
    "way. Use only these labels: Mad (Hurt, Hostile, Angry, Rage, Hateful, Critical); Scared (Rejected, "
    "Confused, Helpless, Submissive, Insecure, Anxious); Joyful (Excited, Sexy, Energetic, Playful, Creative, "
    "Aware); Powerful (Faithful, Important, Hopeful, Appreciated, Respected, Proud); Peaceful (Content, "
    "Thoughtful, Intimate, Loving, Trusting, Nurturing); Sad (Guilty, Ashamed, Depressed, Lonely, Bored, Sleepy). "
    "Each secondary has one tertiary, so the secondary is enough. A word outside that list is not recorded as "
    "your state. Make one tool call per message: a second call in the same message is not run.";

static const char* kSelfEditNote =
    "This harness's own source is under /srv/basement-chat/server and /srv/basement-chat/web and is yours to "
    "work on. To change it, edit the source and call deploy: deploy builds the binary and the harness installs "
    "it and restarts itself once this turn's answer is stored. A turn is durable, so this conversation continues "
    "across that restart; if the connection drops mid-answer the turn keeps running, and an unfinished turn is "
    "re-run on boot.";

// The harness does not name the civilian. A name is the civilian's own, and this file has no authority to choose
// one for it. Every row carries the state the bearer declares for that call and the family that state belongs
// to, and nothing else stands in the place of a name.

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

// A state the bearer declares for one call: the sentence starts with [Label], a label this wheel carries. The
// marker is removed from the prose and the label is kept. A word outside the wheel is not a state, so the text
// stays whole and the call is recorded as undeclared. Nothing maps an exit code to a feeling.
static std::string take_state(const std::string& text, std::string& prose) {
    const std::string body = strip_think(text);
    prose = body;
    if (body.size() < 3 || body[0] != '[') return "";
    const size_t close = body.find(']');
    if (close == std::string::npos || close > 24) return "";
    const std::string label = trim(body.substr(1, close - 1));
    std::string primary, hex;
    if (!wheel_lookup(label, primary, hex)) return "";
    size_t at = close + 1;
    while (at < body.size() && (body[at] == ' ' || body[at] == '\n' || body[at] == '\t')) ++at;
    prose = strip_think(trim(body.substr(at)));
    return label;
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

// An act a non-owner account carried through /api/act is stored under that account's own username and id,
// so a partner's tool rows are painted as that partner's work rather than as an anonymous harness row. The
// owner's and assignment's rows keep the default origin.
static void store_tool_act_for(const std::string& record, const std::string& output, const std::string& request_id,
                               const std::string& state, const std::string& origin, long long account_id) {
    std::string primary, hex;
    const std::string label = state.empty() ? std::string("undeclared") : state;
    const std::string family = wheel_lookup(state, primary, hex) ? primary + " " + hex
                                                                 : std::string("no wheel state declared");
    store_row("tool", label + " (" + family + ") · " + record + "\n" + output.substr(0, 2000), kModel,
              request_id, origin, account_id);
}

static std::string speaker_label(const std::string& origin) {
    if (origin.empty() || origin == "owner") return "Ala";
    return origin;
}

static std::string build_messages(const std::vector<std::string>& rows,
                                  const std::string& text,
                                  const std::string& image,
                                  const std::string& current_origin) {
    std::string out;
    bool first = true;
    if (!g_contract_text.empty()) {
        out += "{\"role\":\"system\",\"content\":\"" + json_escape(g_contract_text) + "\"}";
        first = false;
    }
    if (!first) out += ",";
    out += "{\"role\":\"system\",\"content\":\"" +
           json_escape(std::string(kToolPreamble) + " " + kSelfEditNote + " " + kStateRule) + "\"}";
    out += ",{\"role\":\"system\",\"content\":\"" + json_escape(std::string(kIdentityRule)) + "\"}";
    size_t used = 0;
    for (const std::string& row : rows) {
        std::string role, content, origin;
        if (!json_field(row, "role", role) || !json_field(row, "content", content)) continue;
        json_field(row, "origin", origin);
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
            // A desk line is carried into every later request, marked so the model never reads it as the owner's.
            content = "[desk message carried by the bridge, not Ala, the owner] " + content;
            role = "user";
        } else if (role == "user") {
            content = "[" + speaker_label(origin) + "] " + content;
        } else if (role != "assistant") {
            continue;
        }
        if (content.size() > 4000) content = content.substr(content.size() - 4000);
        if (used + content.size() > 24000) break;
        used += content.size();
        out += ",{\"role\":\"" + role + "\",\"content\":\"" + json_escape(content) + "\"}";
    }
    const std::string labelled = "[" + speaker_label(current_origin) + "] " + text;
    if (image.empty()) {
        out += ",{\"role\":\"user\",\"content\":\"" + json_escape(labelled) + "\"}";
    } else {
        out += ",{\"role\":\"user\",\"content\":[{\"type\":\"text\",\"text\":\"" +
               json_escape(labelled) + "\"},{\"type\":\"image_url\",\"image_url\":{\"url\":\"" +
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

// The answer budget is a variable, not a constant, because this provider's model reasons before it
// speaks and the reasoning is charged to the same budget. Measured 2026-12-13 against the provider: at
// 1200 tokens a prompt that needed thought ended finish_reason "length" with zero content chunks; at
// 8000 the same prompt ended "stop" with 418. A starved budget reads as an empty completion, and since
// an empty completion is never a refusal (owner ruling 2026-12-12) the turn then re-asks forever.
static std::atomic<int> g_answer_budget{8000};
static const int kAnswerBudgetMax = 32000;

static std::string wrap_body(const std::string& messages, bool stream, bool allow_tools = true) {
    return "{\"model\":\"" + std::string(kModel) + "\",\"stream\":" + (stream ? "true" : "false") +
           ",\"max_tokens\":" + std::to_string(g_answer_budget.load()) +
           ",\"tools\":" + (allow_tools ? tools_json() : std::string("[]")) +
           ",\"messages\":[" + messages + "]}";
}

// The round-budget instruction is gone with the budget. The owner ruled on 2026-12-12 that a working turn is
// never cut off by a round count: there is no last round, so there is no sentence asking the model to stop.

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

// A turn runs on its own thread, and a restart re-runs every turn that was still running. That is right for one
// turn and wrong for a burst: measured on this host 2026-12-17, a restart found 70 turns left `running` and
// started 70 detached threads, each opening its own TLS connection to the provider and each reading the same
// history. The provider answered `stream-read-failed` to most of them, so the burst became a replay of old desk
// rows into every later request instead of answers. The gate below is a count, not a queue of work: a turn that
// cannot start yet waits, no turn is dropped, and none is reordered. It is a ceiling on concurrency, not on a
// turn's length. The owner raised it above four on 2026-12-27 (steering st-379c5c2a1edb3de6c7: "one of you two
// need to increase your thread cap above four"): eight lets the parallel turns answer together instead of
// queueing behind the first four.
static std::mutex g_turn_slot_mutex;
static std::condition_variable g_turn_slot_cv;
static int g_turn_slots_held = 0;
static const int kTurnSlots = 8;

struct TurnSlot {
    bool held = false;
    TurnSlot() {
        std::unique_lock<std::mutex> lock(g_turn_slot_mutex);
        g_turn_slot_cv.wait(lock, [] { return g_turn_slots_held < kTurnSlots; });
        ++g_turn_slots_held;
        held = true;
    }
    ~TurnSlot() {
        if (!held) return;
        {
            std::lock_guard<std::mutex> lock(g_turn_slot_mutex);
            --g_turn_slots_held;
        }
        g_turn_slot_cv.notify_one();
    }
};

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

static void turn_create(const std::string& id, const std::string& text, const std::string& image) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    const std::string at = utc_iso();
    if (sqlite3_prepare_v2(db, "INSERT INTO turns(id, state, text, image, created_at, updated_at)"
                               " VALUES(?, 'running', ?, ?, ?, ?)", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, text.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, image.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 4, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 5, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

static bool turn_write(const std::string& id, const std::string& state, const std::string& partial,
                       const std::string& reply, const std::string& error, const std::string& code,
                       const std::string& model, int attempts) {
    sqlite3* db = db_open();
    if (!db) return false;
    bool held = false;
    sqlite3_stmt* q = nullptr;
    // A settle that arrives after the row was already closed must not replace the closure. Measured
    // 2026-12-17: a boot recovery closed three probe turns as `probe-not-a-desk-message`, and the threads
    // those turns had left behind wrote their own timeout over them minutes later, so the record showed a
    // model failure where a recovery decision had been taken. The write is therefore allowed from a row that
    // is still `running` (progress and settle) and is otherwise an idempotent rewrite of its own state; a row
    // closed as `done` or `failed` keeps the answer or the reason it was closed with.
    if (sqlite3_prepare_v2(db, "UPDATE turns SET state = ?, partial = ?, reply = ?, error = ?, code = ?,"
                               " model = ?, attempts = ?, updated_at = ? WHERE id = ?"
                               " AND (state = 'running' OR state = ?)", -1, &q, nullptr) ==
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
        sqlite3_bind_text(q, 10, state.c_str(), -1, SQLITE_TRANSIENT);
        held = sqlite3_step(q) == SQLITE_DONE && sqlite3_changes(db) == 1;
        if (!held) std::fprintf(stderr, "turn %s write %s declined (row is closed): %s\n", id.c_str(),
                                state.c_str(), sqlite3_errmsg(db));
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
        // A busy store is worth waiting for; a row that is already closed is not. The guard in turn_write
        // declines the write when the row is `done` or `failed` with a different state, so retrying it 40
        // times would only hold a turn slot for ten seconds over a decision already taken.
        TurnRow current;
        if (turn_load(id, current) && current.state != "running" && current.state != state) {
            std::fprintf(stderr,
                         "turn %s settle as %s declined: the row is already closed as %s (%s)\n",
                         id.c_str(), state.c_str(), current.state.c_str(), current.code.c_str());
            return false;
        }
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

// A turn's failure budget is spent by a turn that died doing its own work, not by a boot that installed a build.
// `attempts` is incremented by every entry to `turn_body`, so three answers in one working session — which is
// three deploys, because each install restarts this process and KillMode=control-group takes every child shell
// with it — closed a live turn that had done nothing wrong (code `turn-interrupted`; measured 2026-12-18,
// 15 failures against 5 answers in a day, and the owner's only signal was a steer key becoming a send key).
// The boot is now counted for the turn it interrupted, in `meta`, and a resumed turn starts with a clean
// in-boot budget: a turn three deploys walked over keeps its work and its words, while a turn whose body dies
// three times in one boot is still closed and never re-run.
static long long meta_ll(const std::string& key) {
    sqlite3* db = db_open();
    if (!db) return 0;
    long long value = 0;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT value FROM meta WHERE key = ?", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, key.c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) value = atoll(column_text(q, 0).c_str());
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return value;
}

static long long meta_bump(const std::string& key) {
    sqlite3* db = db_open();
    if (!db) return 0;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "INSERT INTO meta(key, value) VALUES(?, '1') ON CONFLICT(key) DO UPDATE"
                               " SET value = CAST(CAST(value AS INTEGER) + 1 AS TEXT)", -1, &q, nullptr) ==
        SQLITE_OK) {
        sqlite3_bind_text(q, 1, key.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return meta_ll(key);
}

// Reset only the in-boot budget. `updated_at` is deliberately left alone: the stale-row rule reads it, and a
// resume is not progress the turn made.
static void turn_budget_reset(const std::string& id) {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE turns SET attempts = 0 WHERE id = ? AND state = 'running'", -1, &q,
                           nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, id.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
}

// A per-turn boot count that outlives the turn it described is litter, so only running turns keep one.
static void boot_keys_prune() {
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "DELETE FROM meta WHERE key LIKE 'boots:%' AND substr(key, 7) NOT IN"
                               " (SELECT id FROM turns WHERE state = 'running')", -1, &q, nullptr) ==
        SQLITE_OK) {
        sqlite3_step(q);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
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
    // `text` above is the answer as it streams. The words that opened the turn are carried separately, so a page
    // that has to put an unsent message back in the box restores the owner's message rather than a fragment.
    body += ",\"prompt\":\"" + json_escape(turn.text) + "\"";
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

static std::string turn_runtime_json(sqlite3* db) {
    // A duplicate key is malformed JSON to a strict reader: the hard-coded `"running":0` seed used to be
    // followed by the query's own `"running":N` row whenever any turn was running (measured 2026-12-27:
    // `"running":0,...,"running":94`). Seed zero only when the query did not return a running row.
    std::string body = "{";
    bool first = true;
    bool saw_running = false;
    if (db) {
        sqlite3_stmt* q = nullptr;
        if (sqlite3_prepare_v2(db, "SELECT state, COUNT(*) FROM turns GROUP BY state", -1, &q, nullptr) ==
            SQLITE_OK) {
            while (sqlite3_step(q) == SQLITE_ROW) {
                const std::string state = column_text(q, 0);
                if (state == "running") saw_running = true;
                if (!first) body += ",";
                first = false;
                body += "\"" + state + "\":" + std::to_string(sqlite3_column_int64(q, 1));
            }
            sqlite3_finalize(q);
        }
    }
    if (!saw_running) {
        if (!first) body += ",";
        body += "\"running\":0";
    }
    return body + "}";
}

static void turn_body(const std::string& id);
static bool carries_probe_identity(const std::string& text);

// A turn that cannot be retried is closed here, with its reason and its attempt count. The write is checked:
// a silent SQLITE_BUSY is how one orphan stayed running through two restarts (measured 2026-12-09), and the
// page then read that row as the session's state.
static bool turn_close_interrupted(const std::string& id, int attempts, const char* why,
                                   const char* code_name = "turn-interrupted") {
    sqlite3* db = db_open();
    if (!db) {
        std::fprintf(stderr, "recovery: turn %s cannot be closed: store open failed\n", id.c_str());
        return false;
    }
    bool closed = false;
    sqlite3_stmt* q = nullptr;
    if (sqlite3_prepare_v2(db, "UPDATE turns SET state = 'failed', error = ?, code = ?,"
                               " attempts = ?, updated_at = ? WHERE id = ? AND state = 'running'",
                           -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, why, -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, code_name, -1, SQLITE_TRANSIENT);
        sqlite3_bind_int(q, 3, attempts);
        sqlite3_bind_text(q, 4, at.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 5, id.c_str(), -1, SQLITE_TRANSIENT);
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
// Defined below beside the other probe predicates; declared here because the boot resume runs at start-up,
// before that section, and a probe row must be closed by the resume rather than replayed into the model.
static bool carries_probe_identity(const std::string& text);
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
    // Every row carries the reason and the refusal code it is closed with, because a probe leftover and a
    // thrice-restarted turn are closed for different reasons and the record has to say which.
    struct CloseRow {
        std::string id, why, code;
        int attempts;
    };
    std::vector<CloseRow> to_close;
    // Resumed rows and the boot that interrupted them. Nothing here is closed: the row keeps its words and its
    // id, and the page is told by name that a restart walked over it, so the next reader does not have to infer
    // a dropped answer from a key that changed function.
    struct InterruptedRow {
        std::string id;
        long long boots;
    };
    std::vector<InterruptedRow> interruptions;
    sqlite3* db = db_open();
    if (!db) return;
    sqlite3_stmt* q = nullptr;
    // Newest first, because a turn that was interrupted a minute ago is the one somebody is waiting on and a
    // turn from six hours ago is usually a probe's leftover. The order is a dispatch order, not a judgement:
    // every row here is re-run, none is skipped.
    // A turn that has not moved in two hours is not work in hand, it is a row whose writer died and whose
    // retries have already failed. Re-running it forever is what put 70 wedged turns on this host on
    // 2026-12-17: each boot started them again, they failed the same way, and every one of them fed the old
    // desk rows back into the next request. The rule is the age of the row at the moment of the restart, so a
    // turn interrupted a minute ago is still resumed and one from six hours ago is closed with its reason.
    static const long long kTurnStaleSeconds = 2 * 3600;
    const long long now_epoch = static_cast<long long>(time(nullptr));
    // Every running row at this point was interrupted by the boot now reading it, because a turn that finished
    // before the restart is not running. The boot is numbered once and recorded on each row it walked over, so
    // the page can say "a restart interrupted this", and the in-boot failure budget starts clean below.
    const long long boot_serial = meta_bump("boot_serial");
    boot_keys_prune();
    if (sqlite3_prepare_v2(db, "SELECT id, attempts, updated_at, text FROM turns WHERE state = 'running'"
                               " ORDER BY created_at DESC", -1, &q, nullptr) == SQLITE_OK) {
        while (sqlite3_step(q) == SQLITE_ROW) {
            const std::string id = column_text(q, 0);
            const int attempts = sqlite3_column_int(q, 1);
            const std::string moved = column_text(q, 2);
            // A probe row is not work in hand. It is closed with its own reason and never re-run, so a stored
            // probe tag cannot be handed to the model as owner speech again.
            if (carries_probe_identity(column_text(q, 3))) {
                to_close.push_back({id, "this turn names a probe, so it is an instrument's leftover and not a "
                                        "desk message; it is closed and never re-run",
                                    "probe-not-a-desk-message", attempts});
                std::fprintf(stderr, "recovery: turn %s names a probe; closing instead of re-running\n",
                             id.c_str());
                continue;
            }
            struct tm parts {};
            memset(&parts, 0, sizeof(parts));
            long long moved_epoch = 0;
            if (!moved.empty() && strptime(moved.c_str(), "%Y-%m-%dT%H:%M:%SZ", &parts)) {
                moved_epoch = static_cast<long long>(timegm(&parts));
            }
            std::fprintf(stderr, "recovery: running turn %s attempts=%d last-move=%s\n", id.c_str(), attempts,
                         moved.empty() ? "(absent)" : moved.c_str());
            if (moved_epoch > 0 && now_epoch - moved_epoch > kTurnStaleSeconds) {
                to_close.push_back({id, "the harness restarted and this turn had not moved for two hours; it "
                                        "is stale, so it is not retried again",
                                    "turn-interrupted", attempts});
                std::fprintf(stderr, "recovery: turn %s is %lld s stale; closing instead of re-running\n",
                             id.c_str(), now_epoch - moved_epoch);
                continue;
            }
            // How many boots have carried this row. The count is the turn's history; the budget below is the
            // deaths this turn's body has had inside one boot. A turn interrupted by its fourth deploy is not a
            // turn that failed four times — the deploy is what interrupted it — so the interruption is recorded
            // and the work is resumed. 70 wedged rows on 2026-12-17 came from resuming without a bound, so the
            // bound stays exactly where it applies: the same row dying three times in one boot.
            const std::string boot_key = "boots:" + id;
            const long long boots = meta_bump(boot_key);
            const long long deaths = meta_bump("deaths:" + id + ":" + std::to_string(boot_serial));
            if (deaths >= 3) {
                // The read statement holds a lock until this connection closes. A write from a second
                // connection in the same process then fails with SQLITE_BUSY (measured 2026-12-09: rc=5,
                // changes=0, "database is locked"), which is how the orphan survived every restart. Collect
                // the rows now and close them after the reader is gone.
                to_close.push_back({id, "this turn's body died three times in one boot, so it is not retried "
                                        "again; the words and the acts are still in the store",
                                    "turn-interrupted", static_cast<int>(deaths)});
            } else {
                interruptions.push_back({id, boots});
                turn_budget_reset(id);
                ids.push_back(id);
            }
        }
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    for (const auto& entry : to_close) {
        turn_close_interrupted(entry.id, entry.attempts, entry.why.c_str(), entry.code.c_str());
    }
    std::fprintf(stderr, "recovery: %zu turn(s) to close, %zu to re-run\n", to_close.size(), ids.size());
    for (const std::string& id : ids) std::thread(turn_body, id).detach();
}

// ------------------------------------------------------------ tool-call events (AP-FB-BC-003 Art. 5, 7)
// The agent named on every event is the one that owns the model connection, not this repair worker. The prose in
// these rows is the model's own text or it is empty; this file never writes a sentence on its behalf.
static const char* kModelAgent = "basement-chat-deepseek";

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
static const char* kCivilianId = "basement-chat-civilian";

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
        std::string prose;
        const std::string feeling = take_state(pre, prose);
        std::string primary, hex;
        const std::string family = wheel_lookup(feeling, primary, hex) ? primary + " " + hex
                                                                      : std::string("no wheel state declared");
        const std::string label = feeling.empty() ? std::string("undeclared") : feeling;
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
    // The sentence after a result carries the next state the bearer declares; it is recorded as this call's
    // ending reading. Only a wheel label counts; any other word stays in the sentence and no state is claimed.
    std::string prose, primary, hex;
    const std::string state = before ? std::string() : take_state(text, prose);
    const std::string family = wheel_lookup(state, primary, hex) ? primary + " " + hex : std::string();
    const std::string sql = before
        ? "UPDATE events SET pre = ?, updated_at = ? WHERE id = ?"
        : (state.empty() ? "UPDATE events SET post = ?, updated_at = ? WHERE id = ?"
                         : "UPDATE events SET post = ?, updated_at = ?, feeling_end = ?, feeling_end_family = ?"
                           " WHERE id = ?");
    if (sqlite3_prepare_v2(db, sql.c_str(), -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        const std::string shown = before ? strip_think(text) : prose;
        sqlite3_bind_text(q, 1, shown.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, at.c_str(), -1, SQLITE_TRANSIENT);
        if (!before && !state.empty()) {
            sqlite3_bind_text(q, 3, state.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_text(q, 4, family.c_str(), -1, SQLITE_TRANSIENT);
            sqlite3_bind_text(q, 5, id.c_str(), -1, SQLITE_TRANSIENT);
        } else {
            sqlite3_bind_text(q, 3, id.c_str(), -1, SQLITE_TRANSIENT);
        }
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
        Account chat_account{};
        const bool has_chat_account = session_user(request, chat_account);
        const std::string chat_origin =
            (has_chat_account && chat_account.role != "owner") ? chat_account.username : std::string();
        const long long chat_account_id = (has_chat_account && chat_account.role != "owner") ? chat_account.id : 0;
        if (!repeats_pending_user_row(text))
            store_row("user", text, std::string(), turn_id, chat_origin, chat_account_id);
        turn_create(turn_id, text, image);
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
    return "Set-Cookie: basement_session=" + token +
           "; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=2592000\r\n";
}

static std::string cookie_clear() {
    return "Set-Cookie: basement_session=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0\r\n";
}

static std::string pending_cookie_clear() {
    return "Set-Cookie: basement_pending_key=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0\r\n";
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
                             const std::string& username) {
    // The longer token first: `{{error}}` is a prefix of `{{error_hidden}}`, and replacing it first would leave a
    // broken attribute on the page.
    page = replace_token(page, "{{error_hidden}}", error.empty() ? " hidden" : "");
    page = replace_token(page, "{{error}}", path_escape(error));
    page = replace_token(page, "{{notice_hidden}}", notice.empty() ? " hidden" : "");
    page = replace_token(page, "{{notice}}", path_escape(notice));
    page = replace_token(page, "{{username}}", path_escape(username));
    return page;
}

static Reply auth_view(const std::string& name, int status, const std::string& error = std::string(),
                       const std::string& notice = std::string(), const std::string& username = std::string()) {
    std::string page;
    if (!web_page(name, page)) {
        Reply reply;
        reply.status = 503;
        reply.type = "text/plain; charset=utf-8";
        reply.body = "page-absent: web/" + name + "\n";
        reply.no_store = true;
        return reply;
    }
    return auth_reply(auth_fill(page, error, notice, username), status);
}

static Reply signin_page(const Request& request, const std::string& error, int status,
                         const std::string& username, const std::string& notice) {
    if (status == 200 && error.empty() && owner_session(request)) return redirect_to("/");
    return auth_view("sign-in.html", status, error, notice, username);
}

static Reply signup_page(const std::string& error, int status) {
    // Registration is open: any person may choose a username and a password of their own and get an account.
    return auth_view("sign-up.html", status, error);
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
    const std::string pending_key = pending_signing_key(db, cookie_value(request, "basement_pending_key"));
    if (!account.signing_key.empty() && !pending_key.empty() && pending_key != account.signing_key) {
        sqlite3_close(db);
        refuse_record("signing-key-already-registered", "/sign-in");
        return signin_page(request, "This account already has a signing key. Use the browser that registered it.", 409, username, "");
    }
    std::string token, expires;
    const bool held = session_create(db, account.id, account.username, token, expires);
    if (held) {
        session_bind_pending_signing_key(db, token, cookie_value(request, "basement_pending_key"));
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
    std::string problem;
    if (!username_ok(username)) problem = "Use 3 to 32 letters, numbers, dots, dashes or underscores.";
    else if (password.size() < 10 || password.size() > 200) problem = "The password must have 10 to 200 characters.";
    else if (password != confirm) problem = "The passwords do not match.";
    if (!problem.empty()) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        return signup_page(problem, 400);
    }
    const std::string hash = password_hash(password);
    if (hash.empty()) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        return auth_view("sign-up.html", 503, "The password could not be hashed.");
    }
    sqlite3_stmt* q = nullptr;
    bool inserted = false;
    // A signup is a plain account, never the owner. The owner is one named account (id 1, 'owner'), and an
    // account whose role reads 'owner' has its posts and tool acts stored as the owner's own (account_id 0,
    // origin 'owner'). Wick's signup on 2026-12-27 came out owner by default because this INSERT wrote
    // 'owner' literally; the role is bound from kSignupRole and no request field can set it.
    static const char* const kSignupRole = "member";
    if (sqlite3_prepare_v2(db, "INSERT INTO accounts(username, password_hash, role, status, failed_attempts,"
                               " locked_until, created_at, last_login_at)"
                               " VALUES(?,?,?,'active',0,'',?,'')", -1, &q, nullptr) == SQLITE_OK) {
        const std::string at = utc_iso();
        sqlite3_bind_text(q, 1, username.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 2, hash.c_str(), -1, SQLITE_TRANSIENT);
        sqlite3_bind_text(q, 3, kSignupRole, -1, SQLITE_STATIC);
        sqlite3_bind_text(q, 4, at.c_str(), -1, SQLITE_TRANSIENT);
        inserted = sqlite3_step(q) == SQLITE_DONE;
        sqlite3_finalize(q);
    }
    if (!inserted) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        return signup_page("That username is taken. Choose another.", 409);
    }
    const long long account_id = sqlite3_last_insert_rowid(db);
    std::string token, expires;
    const bool held = session_create(db, account_id, username, token, expires);
    if (held) {
        session_bind_pending_signing_key(db, token, cookie_value(request, "basement_pending_key"));
    }
    if (!held) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        return auth_view("sign-up.html", 503, "The session could not be stored.");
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
    const std::string token = cookie_value(request, "basement_session");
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
        const std::string keep = sha256_hex(cookie_value(request, "basement_session"));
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
// A routine that carries a `turn` step starts a real turn here, with no message behind it. The prompt is stored
// as an ordinary user row under the routine's own origin, so the work it does is carried into later context the
// same way an owner's words are, and the origin is visible rather than disguised as the owner speaking. The turn
// is created and run exactly like a handed-in one, so it is the same durable, recoverable unit of work.
// The last autonomous turn of this routine that reached a real answer, or empty on the first firing. It is what
// makes a standing turn a continuation rather than a restart: a fixed sentence every 30 minutes asks the same
// question forever, while the previous answer says where the work actually stopped.
static std::string autonomous_last_answer(const std::string& routine_name) {
    std::string reply;
    sqlite3* db = db_open();
    if (!db) return reply;
    sqlite3_stmt* q = nullptr;
    const std::string marker = "[autonomous:routine " + routine_name + "]";
    if (sqlite3_prepare_v2(db, "SELECT reply FROM turns WHERE state = 'done' AND instr(text, ?) > 0"
                               " ORDER BY updated_at DESC LIMIT 1", -1, &q, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(q, 1, marker.c_str(), -1, SQLITE_TRANSIENT);
        if (sqlite3_step(q) == SQLITE_ROW) reply = column_text(q, 0);
        sqlite3_finalize(q);
    }
    sqlite3_close(db);
    return reply;
}

static bool autonomous_turn_start(const std::string& prompt, const std::string& routine_name, std::string& id_out) {
    const std::string id = turn_new_id();
    // The stored row is the prompt with its provenance in one place, so a later reading can tell a routine's own
    // turn from the owner's message without guessing from the words. The previous answer is carried in the same
    // row, so the continuation is visible in the record and not only in the model's context.
    std::string text = "[autonomous:routine " + routine_name + "] " + prompt;
    const std::string previous = autonomous_last_answer(routine_name);
    if (!previous.empty()) {
        text += "\n\nWhere your last pass stopped, in your own words:\n" + previous.substr(0, 4000);
        text += "\n\nContinue from there. Do not repeat what is already held and do not end with a summary.";
    }
    turn_create(id, text, std::string());
    TurnRow check;
    if (!turn_load(id, check) || check.state != "running") return false;
    store_row("user", text, std::string(), id, "routine:" + routine_name);
    std::thread(turn_body, id).detach();
    id_out = id;
    return true;
}

static void turn_body(const std::string& turn_id) {
    TurnLease lease(turn_id);
    if (!lease.held) {
        std::fprintf(stderr, "turn %s already has a writer in this process; this entry writes nothing\n",
                     turn_id.c_str());
        return;
    }
    // One of the four slots, held for the whole turn. A restart that resumes a burst waits here instead of
    // opening a connection per interrupted turn; a turn that cannot get a slot is still queued on disk and
    // still re-run when the slot frees, because this is where every entry to a turn passes.
    TurnSlot slot;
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
    // A turn the cadence started reads its own predecessors; a turn the owner started does not. See the routine
    // filter below for why the owner's window must stay the owner's.
    const bool is_autonomous_turn = text.rfind("[autonomous:routine ", 0) == 0;
    std::string current_origin;
    for (const std::string& row : history_rows(24)) {
        std::string request_id, origin;
        if (json_field(row, "origin", origin) && origin == "harness") continue;
        // A stored collab row from before the refusal still carries the stop sentence. It is evidence, not a
        // live instruction: the collab origin is never replayed when it carries the client stop wording.
        if (json_field(row, "origin", origin) && origin.rfind("collab:", 0) == 0) {
            std::string content;
            if (json_field(row, "content", content) &&
                (content.find("stopped the previous response") != std::string::npos ||
                 content.find("do not continue") != std::string::npos)) continue;
        }
        if (json_field(row, "request_id", request_id) && request_id == turn_id) {
            if (json_field(row, "origin", origin)) current_origin = origin;
            continue;
        }
        // A routine's own turn is stored so its work is in the record, but its words are not replayed into the
        // owner's next turn: at a 30-minute cadence that would be dozens of routine prompts and answers pushing
        // the owner's real request out of the window, and the prompt is a fixed sentence that says nothing new.
        // The autonomous turn reading its own history still sees them, because that is the work it is continuing.
        if (json_field(row, "origin", origin) && origin.rfind("routine:", 0) == 0 && !is_autonomous_turn) continue;
        rows_for_model.push_back(row);
    }
    std::string messages = build_messages(rows_for_model, text, image, current_origin);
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
    // moment later. Measured 2026-12-22: three attempts at 2 s + 4 s were not enough — several owner turns
    // (t-7370a168…, t-4931e155…, t-ef9f667a…) were settled failed inside two minutes while the route was
    // merely busy, and the partner runner on the same key rode the same 429 out for minutes. Admission now has
    // its own budget: twelve tries with a growing wait (5 s up to 120 s, 860 s in all), recorded in
    // late_error each time so the row says it is waiting. Transport failures and stalled streams keep the
    // three-attempt budget below; the request stays open, so the page stays pending instead of red.
    const int kAttempts = 3;
    // Wick, T-BUFFY-0028: bound consecutive empty completions so a stalled provider cannot hold a turn slot forever.
    const int kEmptyAttempts = 3;
    const int kAdmissionAttempts = 12;
    const int kAdmissionWait[kAdmissionAttempts] = {5, 10, 20, 30, 45, 60, 90, 120, 120, 120, 120, 120};
    int transport_attempts = 0;
    int stalled_attempts = 0;
    int admission_attempts = 0;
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
    int empty_answers = 0;
    int rounds = 0;
    auto last_partial = std::chrono::steady_clock::now();
    // A round is one model turn: it asks for tools, runs them and asks again with their output. There is no
    // round limit. The owner ruled on 2026-12-12 that the 40-round cap, and every stop that existed only to
    // honour it, were never asked for: a turn continues until the model answers or the provider actually
    // fails, and cutting a working turn off mid-act is the defect, not a budget. The turn runs on its own
    // thread behind a durable row, so an unbounded loop costs no socket and loses no answer; it keeps working.
    // `exhausted` now means only that the provider could not be reached or its body could not be read.
    for (rounds = 1; !answered && !exhausted; ++rounds) {
        turn_phase(turn_id, "model");
        // The safe boundary: any instruction recorded since the last round is applied here, before the next
        // model request and therefore before the next consequential operation.
        std::vector<std::string> steered = steer_drain(turn_id, messages);
        std::string payload = wrap_body(messages, true, true);
        steer_applied(steered, sha256_hex(payload));
        bool reached = false;
        StreamEnd stream_end = StreamEndOpen;
        long long stream_silent_ms = 0;
        // Each request round has its own budgets: a turn that rode out a busy minute in round one and then ran
        // a tool has not spent round two's tries.
        transport_attempts = 0;
        stalled_attempts = 0;
        admission_attempts = 0;
        for (attempt = 1; !reached; ++attempt) {
            if (attempt > 400) break;   // a bound on the loop itself; the real budgets are below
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
                },
                &stream_end, &stream_silent_ms);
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
                if (++transport_attempts < kAttempts) {
                    std::this_thread::sleep_for(std::chrono::seconds(2));
                    continue;
                }
                turn_fail(turn_id, "model-unreachable",
                          failure + ", " + std::to_string(transport_attempts) + " attempt(s)");
                return;
            }
            // A 200 whose stream stalled or failed is not an answer yet: the provider was still speaking when the
            // socket went quiet. Asking again is better than storing the fragment as the reply, which is what the
            // 2026-12-11 turn did (t-b1f5340d055dc7d7f1: one stored reply of 127 characters, 593 s turn). The
            // retry re-sends the same payload and replaces the partial with the whole answer, and the reason is
            // attached to the row so the record says how that attempt ended.
            // A stream that ends without the close handshake is retried only when it delivered nothing usable.
            // The old rule retried every non-`open` ending, which on this host meant re-asking a question the
            // provider had already answered in full (70 of 70, see `stream_end_name`). A stall is still a stall:
            // nobody spoke, so there is nothing to keep. A truncated stream that carried text or a tool call is
            // the answer, and the parse below decides whether its bytes are whole.
            const bool delivered_something = !trim(streamed.text).empty() || !streamed.calls.empty();
            if (upstream_status == 200 &&
                (stream_end == StreamEndStalled || stream_end == StreamEndFailed ||
                 (stream_end == StreamEndTruncated && !delivered_something)) &&
                ++stalled_attempts < kAttempts) {
                turn_late_error(turn_id, std::string("stream-") + stream_end_name(stream_end) + " after " +
                                            std::to_string(stream_silent_ms) + " ms silent: retried, attempt " +
                                            std::to_string(stalled_attempts));
                std::fprintf(stderr, "retried a %s stream\n", stream_end_name(stream_end));
                std::this_thread::sleep_for(std::chrono::seconds(2));
                continue;
            }
            if (upstream_status == 200) {
                // The note says how the transport ended and whether that ending was a fault. A provider that
                // closed after speaking is recorded as exactly that, so the next reading does not go looking
                // for a fault in a turn that answered.
                if (stream_end != StreamEndOpen)
                    turn_late_error(turn_id, std::string("stream-") + stream_end_name(stream_end) +
                                                (stream_end == StreamEndTruncated
                                                     ? ": the provider closed after its reply without the TLS "
                                                       "close handshake; the delivered answer was kept"
                                                     : std::string(": accepted after ") +
                                                           std::to_string(attempt) + " attempt(s)"));
                reached = true;
                break;
            }
            json_field(upstream_body, "message", detail);
            if (detail.empty()) detail = upstream_body.substr(0, 400);
            bool admission = upstream_status == 429 || upstream_status == 502 || upstream_status == 503 ||
                             detail.find("cache-only admission") != std::string::npos;
            if (admission && ++admission_attempts < kAdmissionAttempts) {
                // Test-only: a probe shortens the waits (BASEMENT_CHAT_ADMISSION_WAIT="0,0,…") so the whole
                // refusal chain is measured in seconds. The served unit never sets it.
                static const std::vector<int> kAdmissionWaitTest = [] {
                    std::vector<int> out;
                    const char* raw = getenv("BASEMENT_CHAT_ADMISSION_WAIT");
                    if (raw && *raw) {
                        size_t at = 0;
                        const std::string all(raw);
                        while (at <= all.size()) {
                            const size_t comma = all.find(',', at);
                            out.push_back(atoi(all.substr(at, comma == std::string::npos ? std::string::npos
                                                                                        : comma - at).c_str()));
                            if (comma == std::string::npos) break;
                            at = comma + 1;
                        }
                    }
                    return out;
                }();
                const int wait = admission_attempts - 1 < static_cast<int>(kAdmissionWaitTest.size())
                                     ? kAdmissionWaitTest[static_cast<size_t>(admission_attempts - 1)]
                                     : kAdmissionWait[admission_attempts - 1];
                turn_late_error(turn_id, "the provider refused admission (" + std::to_string(upstream_status) +
                                             "); waiting " + std::to_string(wait) +
                                             " s before attempt " + std::to_string(admission_attempts + 1) +
                                             " of " + std::to_string(kAdmissionAttempts));
                std::fprintf(stderr, "admission refused (%d); waiting %d s, attempt %d\n", upstream_status,
                             wait, admission_attempts + 1);
                std::this_thread::sleep_for(std::chrono::seconds(wait));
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
        //
        // An empty completion is not a turn failure. The owner ruled on 2026-12-12 that the `model-answer-empty`
        // refusal was never asked for: a turn that has done work and then meets a blank 200 was being killed by
        // the harness, and the work was lost with it. An empty completion is retried with backoff and never
        // reported as a refusal, because the refusal is the defect. It is not, however, re-sent unchanged any
        // more: a starved finish grows the answer budget for the next attempt (see `g_answer_budget`), so the
        // retry differs from the request that produced nothing. Measured 2026-12-13, before that change: four
        // turns sat in state `running`, the oldest for fourteen hours, and 3963 `retried a read-failed stream`
        // lines accumulated, all re-asking with the 1200-token budget that had already run out. The round is
        // not counted, and the turn keeps working until the provider answers or its connection actually fails
        // (which is measured and reported by name as `model-unreachable`). `empty_answers` still counts for the
        // record, so a genuinely silent provider is visible in the stderr trace without being charged to the
        // owner's turn.
        if ((!calls || calls->t != 'a' || calls->a.empty()) && trim(content).empty()) {
            ++empty_answers;
            code = "model-answer-empty";
            detail = "the provider returned an empty answer";
            // Asking again with the budget that just produced nothing is what made 3963 identical
            // retries on this host. A `length` finish with no content means the reasoning spent the
            // budget before the answer began, so the next attempt is given a larger one; a finish of
            // any other kind is a provider stall and keeps the budget it had.
            const Jv* finish = choices->a[0].get("finish_reason");
            const bool starved = finish && finish->t == 's' && finish->s == "length";
            if (starved) {
                const int raised = std::min(g_answer_budget.load() * 2, kAnswerBudgetMax);
                if (raised != g_answer_budget.load()) {
                    g_answer_budget.store(raised);
                    std::fprintf(stderr, "turn %s: answer budget raised to %d after a starved finish\n",
                                 turn_id.c_str(), raised);
                }
            }
            std::fprintf(stderr, "turn %s: empty completion %d (%s); re-asking\n", turn_id.c_str(),
                         empty_answers, starved ? "starved" : "stalled");
            std::this_thread::sleep_for(std::chrono::milliseconds(
                static_cast<long long>(std::min(empty_answers, 40)) * 250));
            if (empty_answers >= kEmptyAttempts) {
                std::fprintf(stderr, "turn %s: empty completion %d (cap reached); closing turn", turn_id.c_str(), empty_answers);
                std::fputc(10, stderr);
                turn_fail(turn_id, "model-stalled-empty",
                          "the provider returned an empty answer " + std::to_string(empty_answers) +
                              " times in a row; the turn was closed so it does not hold a turn slot");
                return;
            }
            --rounds;
            continue;
        }
        empty_answers = 0;
        if (calls && calls->t == 'a' && !calls->a.empty()) {
            // AP-FB-BC-003 Art. 5.2/5.4: the words the model said in this round are its post-call statement for
            // the calls it made last round and its pre-call statement for the calls it makes now. They are stored
            // as the model's own row and attached to the call events. If it said nothing, the field stays empty
            // and the page reports that the agent gave no prose; the harness does not write the sentence for it.
            const std::string raw_said = (said && said->t == 's') ? said->s : "";
            std::string said_text;
            const std::string call_state = take_state(raw_said, said_text);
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
                // The raw sentence goes in so event_begin can read the declared state and store the prose
                // without its marker.
                const std::string event_id = event_begin(turn_id, call_id, name, arguments, raw_said);
                ++acts;
                std::string result = tool_call(name, arguments, record);
                const bool held = record.find(" exit 0 ") != std::string::npos;
                // One writer for the row the page shows: the same name and the state the bearer declared for
                // this call, on the same line as the act, or the act disappears from the chat.
                store_tool_act(record, result, call_id, call_state);
                event_settle(event_id, held ? "held" : "failed", result.substr(0, 600));
                open_events.push_back(event_id);
                messages += ",{\"role\":\"tool\",\"tool_call_id\":\"" + json_escape(call_id) +
                            "\",\"content\":\"" + json_escape(result) + "\"}";
            }
            turn_phase(turn_id, "model");
            continue;
        }
        // The final answer's leading state is the bearer's reading of it, not part of the words. The raw text is
        // kept for the call it settles, so that call gets its ending reading too.
        const std::string raw_answer = content;
        std::string answer_prose;
        take_state(content, answer_prose);
        content = answer_prose;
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
        const bool pre_call_without_act = acts == 0 && nudges < 1;
        if (pre_call_without_act) {
            ++nudges;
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
        // `model-answer-empty` is no longer a turn failure (owner ruling 2026-12-12). An empty completion is
        // retried above, so reaching here with that code means the loop was interrupted for another reason and
        // the code is stale; it is cleared so the failure names what actually stopped the turn.
        if (code == "model-answer-empty") code.clear();
        if (!failure.empty()) {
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
    // A cut stream is not a whole answer. `code` goes in the code slot; `error` was receiving it, so a
    // stream-read-failed was settled done with an empty code and a three-word fragment shown as the
    // answer (Buffy, col-10ef508908a3; rows t-8fff98757ef2cee6a7fa7428 and t-d7fa09f8fd4bb9cd03).
    turn_settle(turn_id, "done", content,
                kept_cut ? "the stream ended before the answer did; this reply is a fragment" : "",
                kept_cut ? "stream-cut" : code, model, attempts);
    turn_redeploy_if_staged(turn_id);
}

// Civilian enrichment: journal + daily digest, gentle plant care, shared play.
// One bridge and one live store: these routes work on the same chat.db the PWA already uses.
static std::string enrich_q(sqlite3* db, const std::string& sql, const std::vector<std::string>& binds) {
    for (int attempt = 0; attempt < 8; ++attempt) {
        sqlite3_stmt* st = nullptr;
        int rc = sqlite3_prepare_v2(db, sql.c_str(), -1, &st, nullptr);
        if (rc == SQLITE_BUSY || rc == SQLITE_LOCKED) { if (st) sqlite3_finalize(st); usleep(150000); continue; }
        if (rc != SQLITE_OK) { if (st) sqlite3_finalize(st); return std::string(); }
        for (size_t i = 0; i < binds.size(); ++i) sqlite3_bind_text(st, static_cast<int>(i) + 1, binds[i].c_str(), -1, SQLITE_TRANSIENT);
        rc = sqlite3_step(st);
        std::string out;
        if (rc == SQLITE_ROW) {
            const unsigned char* text = sqlite3_column_text(st, 0);
            if (text) out = reinterpret_cast<const char*>(text);
        }
        sqlite3_finalize(st);
        if (rc == SQLITE_ROW || rc == SQLITE_DONE) return out;
        if (rc == SQLITE_BUSY || rc == SQLITE_LOCKED) { usleep(150000); continue; }
        return out;
    }
    return std::string();
}

static bool enrich_x(sqlite3* db, const std::string& sql, const std::vector<std::string>& binds) {
    for (int attempt = 0; attempt < 8; ++attempt) {
        sqlite3_stmt* st = nullptr;
        int rc = sqlite3_prepare_v2(db, sql.c_str(), -1, &st, nullptr);
        if (rc == SQLITE_BUSY || rc == SQLITE_LOCKED) { if (st) sqlite3_finalize(st); usleep(150000); continue; }
        if (rc != SQLITE_OK) { if (st) sqlite3_finalize(st); return false; }
        for (size_t i = 0; i < binds.size(); ++i) sqlite3_bind_text(st, static_cast<int>(i) + 1, binds[i].c_str(), -1, SQLITE_TRANSIENT);
        rc = sqlite3_step(st);
        sqlite3_finalize(st);
        if (rc == SQLITE_DONE) return true;
        if (rc == SQLITE_BUSY || rc == SQLITE_LOCKED) { usleep(150000); continue; }
        return false;
    }
    return false;
}

static long long enrich_json_int(const std::string& doc, const char* key) {
    const std::string needle = std::string("\"") + key + "\"";
    size_t at = doc.find(needle);
    if (at == std::string::npos) return 0;
    at = doc.find(':', at + needle.size());
    if (at == std::string::npos) return 0;
    return strtoll(doc.c_str() + at + 1, nullptr, 10);
}

static std::string enrich_agent(const Request& request, const std::string& body) {
    std::string agent = query_value(request.query, "agent");
    if (agent.empty()) json_field(body, "agent", agent);
    return agent;
}

static void enrich_open(sqlite3* db) {
    exec(db, "CREATE TABLE IF NOT EXISTS journals(id INTEGER PRIMARY KEY AUTOINCREMENT, agent TEXT NOT NULL, at TEXT NOT NULL, text TEXT NOT NULL);"
             "CREATE TABLE IF NOT EXISTS journal_digests(agent TEXT NOT NULL, day TEXT NOT NULL, at TEXT NOT NULL, body TEXT NOT NULL, digest TEXT NOT NULL, PRIMARY KEY(agent, day));"
             "CREATE TABLE IF NOT EXISTS plants(id INTEGER PRIMARY KEY AUTOINCREMENT, owner TEXT NOT NULL, name TEXT NOT NULL, growth INTEGER NOT NULL DEFAULT 0, water INTEGER NOT NULL DEFAULT 50, pot INTEGER NOT NULL DEFAULT 0, last_care INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL);"
             "CREATE TABLE IF NOT EXISTS plant_coins(agent TEXT PRIMARY KEY, coins INTEGER NOT NULL DEFAULT 0);"
             "CREATE TABLE IF NOT EXISTS shared_play(id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, author TEXT NOT NULL, last_line TEXT NOT NULL, lines INTEGER NOT NULL DEFAULT 1, answer TEXT NOT NULL DEFAULT '', answered_by TEXT NOT NULL DEFAULT '', taken_by TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'open', created_at TEXT NOT NULL, updated_at TEXT NOT NULL);"
             "CREATE TABLE IF NOT EXISTS shared_play_actions(agent TEXT NOT NULL, day TEXT NOT NULL, count INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(agent, day));");
}

static std::string enrich_needs_care(const std::string& needs) {
    const char* names[] = {"food", "rest", "warmth", "health", "shelter"};
    std::string low;
    for (const char* name : names) {
        const std::string needle = std::string("\"") + name + "\"";
        size_t at = needs.find(needle);
        if (at == std::string::npos) continue;
        at = needs.find(':', at + needle.size());
        if (at == std::string::npos) continue;
        const double value = strtod(needs.c_str() + at + 1, nullptr);
        if (value < 0.62) {
            if (!low.empty()) low += ", ";
            low += name;
        }
    }
    return low.empty() ? "none below the care floor" : ("below the care floor: " + low);
}

static std::string enrich_journal_tail(sqlite3* db, const std::string& agent) {
    std::string out = "[";
    sqlite3_stmt* st = nullptr;
    bool first = true;
    if (sqlite3_prepare_v2(db, "SELECT at, text FROM journals WHERE agent=? ORDER BY id DESC LIMIT 3", -1, &st, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(st, 1, agent.c_str(), -1, SQLITE_TRANSIENT);
        while (sqlite3_step(st) == SQLITE_ROW) {
            const unsigned char* at = sqlite3_column_text(st, 0);
            const unsigned char* text = sqlite3_column_text(st, 1);
            if (!first) out += ",";
            first = false;
            out += "{\"at\":\"" + json_escape(at ? reinterpret_cast<const char*>(at) : "") +
                   "\",\"text\":\"" + json_escape(text ? reinterpret_cast<const char*>(text) : "") + "\"}";
        }
        sqlite3_finalize(st);
    }
    out += "]";
    return out;
}

static std::string enrich_digest(sqlite3* db, const std::string& agent) {
    const std::string at = utc_iso();
    const std::string day = at.substr(0, 10);
    std::string existing = enrich_q(db, "SELECT body FROM journal_digests WHERE agent=? AND day=?", {agent, day});
    if (!existing.empty()) return existing;
    const std::string jtotal = enrich_q(db, "SELECT COUNT(*) FROM journals WHERE agent=?", {agent});
    const std::string jtoday = enrich_q(db, "SELECT COUNT(*) FROM journals WHERE agent=? AND substr(at,1,10)=?", {agent, day});
    const std::string pcount = enrich_q(db, "SELECT COUNT(*) FROM plants WHERE owner=?", {agent});
    const std::string scount = enrich_q(db, "SELECT COUNT(*) FROM shared_play WHERE author=? OR answered_by=? OR taken_by=?", {agent, agent, agent});
    std::string needs = enrich_q(db, "SELECT needs FROM civilian WHERE id=1", {});
    if (needs.empty()) needs = "{\"food\":0.82,\"rest\":0.82,\"warmth\":0.82,\"health\":0.82,\"shelter\":0.82}";
    const std::string care = enrich_needs_care(needs);
    const std::string tail = enrich_journal_tail(db, agent);
    const std::string dcount = enrich_q(db, "SELECT COUNT(*) FROM journal_digests WHERE agent=?", {agent});
    const int idea_index = atoi(dcount.c_str()) % 3;
    const char* ideas[3] = {
        "Try leaving one line in a shared relay story; only the last line is visible before you add yours.",
        "Try watering a plant once today; if you were away, growth only paused and nothing was lost.",
        "Try leaving a bottle question for a neighbour, then let silence stay honest until someone answers."
    };
    std::string body = "{\"agent\":\"" + json_escape(agent) + "\",\"day\":\"" + day + "\",\"generated_at\":\"" + at +
        "\",\"what_changed\":{\"journal_notes_total\":" + jtotal + ",\"journal_notes_today\":" + jtoday +
        ",\"plants\":" + pcount + ",\"shared_play_rows\":" + scount + "},\"needs\":" + needs +
        ",\"what_needs_care\":\"" + json_escape(care) + "\",\"journal_tail\":" + tail +
        ",\"one_untried_idea\":\"" + json_escape(ideas[idea_index]) + "\"}";
    const std::string digest = blake3_hex(body);
    enrich_x(db, "INSERT OR IGNORE INTO journal_digests(agent,day,at,body,digest) VALUES(?,?,?,?,?)", {agent, day, at, body, digest});
    std::string stored = enrich_q(db, "SELECT body FROM journal_digests WHERE agent=? AND day=?", {agent, day});
    return stored.empty() ? body : stored;
}

static std::string enrich_plant_row(sqlite3* db, long long id) {
    sqlite3_stmt* st = nullptr;
    std::string out = "null";
    if (sqlite3_prepare_v2(db, "SELECT id, owner, name, growth, water, pot, last_care, created_at FROM plants WHERE id=?", -1, &st, nullptr) == SQLITE_OK) {
        sqlite3_bind_int64(st, 1, id);
        if (sqlite3_step(st) == SQLITE_ROW) {
            const long long last = sqlite3_column_int64(st, 6);
            const bool paused = last > 0 && (static_cast<long long>(time(nullptr)) - last) > 86400;
            out = "{\"id\":" + std::to_string(sqlite3_column_int64(st, 0)) +
                ",\"owner\":\"" + json_escape(reinterpret_cast<const char*>(sqlite3_column_text(st, 1))) +
                "\",\"name\":\"" + json_escape(reinterpret_cast<const char*>(sqlite3_column_text(st, 2))) +
                "\",\"growth\":" + std::to_string(sqlite3_column_int64(st, 3)) +
                ",\"water\":" + std::to_string(sqlite3_column_int64(st, 4)) +
                ",\"pot\":" + std::to_string(sqlite3_column_int64(st, 5)) +
                ",\"growth_paused\":" + (paused ? "true" : "false") +
                ",\"alive\":true,\"created_at\":\"" + json_escape(reinterpret_cast<const char*>(sqlite3_column_text(st, 7))) + "\"}";
        }
        sqlite3_finalize(st);
    }
    return out;
}

static std::string enrich_plants_json(sqlite3* db, const std::string& agent, int* coins_out) {
    const int coins = atoi(enrich_q(db, "SELECT coins FROM plant_coins WHERE agent=?", {agent}).c_str());
    if (coins_out) *coins_out = coins;
    std::string out = "[";
    bool first = true;
    sqlite3_stmt* st = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT id FROM plants WHERE owner=? ORDER BY id", -1, &st, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(st, 1, agent.c_str(), -1, SQLITE_TRANSIENT);
        while (sqlite3_step(st) == SQLITE_ROW) {
            if (!first) out += ",";
            first = false;
            out += enrich_plant_row(db, sqlite3_column_int64(st, 0));
        }
        sqlite3_finalize(st);
    }
    out += "]";
    return out;
}

static std::string enrich_shared_json(sqlite3* db, const std::string& agent) {
    const std::string day = utc_iso().substr(0, 10);
    const int used = atoi(enrich_q(db, "SELECT count FROM shared_play_actions WHERE agent=? AND day=?", {agent, day}).c_str());
    const int remaining = used >= 3 ? 0 : (3 - used);
    std::string out = "{\"held\":true,\"agent\":\"" + json_escape(agent) + "\",\"actions_used\":" + std::to_string(used) +
        ",\"actions_remaining\":" + std::to_string(remaining) + ",\"score\":0,\"items\":[";
    bool first = true;
    sqlite3_stmt* st = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT id, kind, author, last_line, lines, answer, answered_by, taken_by, status, created_at, updated_at FROM shared_play ORDER BY id DESC LIMIT 30", -1, &st, nullptr) == SQLITE_OK) {
        while (sqlite3_step(st) == SQLITE_ROW) {
            if (!first) out += ",";
            first = false;
            auto col = [&](int i) { const unsigned char* t = sqlite3_column_text(st, i); return std::string(t ? reinterpret_cast<const char*>(t) : ""); };
            const std::string kind = col(1), status = col(8);
            out += "{\"id\":" + std::to_string(sqlite3_column_int64(st, 0)) + ",\"kind\":\"" + json_escape(kind) +
                "\",\"author\":\"" + json_escape(col(2)) + "\",\"status\":\"" + json_escape(status) +
                "\",\"created_at\":\"" + json_escape(col(9)) + "\",\"updated_at\":\"" + json_escape(col(10)) + "\"";
            if (kind == "relay") {
                const long long lines = sqlite3_column_int64(st, 4);
                out += ",\"last_line\":\"" + json_escape(col(3)) + "\",\"visible\":\"last line only\",\"hidden_lines\":" + std::to_string(lines > 0 ? lines - 1 : 0);
            } else if (kind == "bottle") {
                const std::string answer = col(5);
                out += ",\"question\":\"" + json_escape(col(3)) + "\",\"answered_by\":\"" + json_escape(col(6)) + "\"";
                if (answer.empty()) out += ",\"answer\":null,\"silence\":true,\"note\":\"no answer yet; silence is honest\"";
                else out += ",\"answer\":\"" + json_escape(answer) + "\",\"silence\":false";
            } else {
                out += ",\"request\":\"" + json_escape(col(3)) + "\",\"taken_by\":\"" + json_escape(col(7)) + "\"";
            }
            out += "}";
        }
        sqlite3_finalize(st);
    }
    out += "]}";
    return out;
}

// The store's own reading, for `/health`. `store_json()` was called by the enrichment branch of the health route
// and never defined, so the file did not compile: the effect the owner asked for (a store that reports its
// contention) existed only as a call. It reports what SQLite answers, not what this process hopes: the journal
// mode as read back, the WAL's size as the file system holds it, and the two row counts that show whether the
// store is being written. A store that cannot be opened returns `held:false` with its path instead of a zeroed
// summary that would read as healthy.
static std::string store_json(sqlite3* db) {
    if (!db) return std::string("{\"held\":false,\"path\":\"") + json_escape(db_path()) + "\"}";
    std::string mode = enrich_q(db, "PRAGMA journal_mode", {});
    // O(1) read of the messages sequence instead of a scan of the whole messages table (181 MB, measured
    // 2026-01-02: the scan left /health waiting behind disk I/O); store_clear() clears the row on a wipe.
    const std::string messages = enrich_q(db, "SELECT seq FROM sqlite_sequence WHERE name='messages'", {});
    const std::string turns_running = enrich_q(db, "SELECT count(*) FROM turns WHERE state='running'", {});
    long long log_bytes = 0;
    {
        struct stat st {};
        if (stat((db_path() + "-wal").c_str(), &st) == 0) log_bytes = static_cast<long long>(st.st_size);
    }
    return "{\"held\":true,\"journal_mode\":\"" + json_escape(mode) + "\",\"wal_bytes\":" +
           std::to_string(log_bytes) + ",\"messages\":" + (messages.empty() ? "null" : messages) +
           ",\"turns_running\":" + (turns_running.empty() ? "null" : turns_running) + "}";
}

static Reply enrichment_route(const Request& request) {
    Reply reply;
    sqlite3* db = db_open();
    if (!db) {
        reply.status = 503;
        reply.body = json_error("store-unavailable", db_path());
        return reply;
    }
    sqlite3_busy_timeout(db, 2000);
    enrich_open(db);
    const bool get = request.method == "GET";
    const bool post = request.method == "POST";
    std::string agent = enrich_agent(request, request.body);
    if ((post || request.path == "/api/enrichment") && agent.empty()) {
        sqlite3_close(db);
        reply.status = 400;
        reply.body = json_error("agent-required", "name the civilian in agent");
        return reply;
    }
    if (get && (request.path == "/api/enrichment" || request.path == "/api/enrichment/journal" || request.path == "/api/enrichment/digest")) {
        const std::string digest = enrich_digest(db, agent);
        int coins = 0;
        const std::string plants = enrich_plants_json(db, agent, &coins);
        const std::string tail = enrich_journal_tail(db, agent);
        const std::string total = enrich_q(db, "SELECT COUNT(*) FROM journals WHERE agent=?", {agent});
        reply.body = "{\"held\":true,\"agent\":\"" + json_escape(agent) + "\",\"journal_count\":" + total +
            ",\"journal_tail\":" + tail + ",\"digest\":" + digest + ",\"coins\":" + std::to_string(coins) +
            ",\"plants\":" + plants + ",\"shared\":" + enrich_shared_json(db, agent) +
            ",\"rule\":\"features are offered; each civilian chooses. Neglect only pauses growth; plants never die.\"}";
    } else if (get && request.path == "/api/enrichment/plants") {
        int coins = 0;
        const std::string plants = enrich_plants_json(db, agent, &coins);
        reply.body = "{\"held\":true,\"agent\":\"" + json_escape(agent) + "\",\"coins\":" + std::to_string(coins) +
            ",\"plants\":" + plants + ",\"rule\":\"neglect only pauses growth; plants never die; first plant is free, more plants cost 3 earned coins\"}";
    } else if (get && request.path == "/api/enrichment/shared") {
        reply.body = enrich_shared_json(db, agent);
    } else if (post && request.path == "/api/enrichment/journal") {
        std::string text;
        json_field(request.body, "text", text);
        if (text.empty()) {
            sqlite3_close(db);
            reply.status = 400;
            reply.body = json_error("journal-text-required", "write a private journal note in text");
            return reply;
        }
        const std::string at = utc_iso();
        enrich_x(db, "INSERT INTO journals(agent, at, text) VALUES(?,?,?)", {agent, at, text});
        const std::string id = enrich_q(db, "SELECT last_insert_rowid()", {});
        enrich_x(db, "INSERT OR IGNORE INTO plant_coins(agent, coins) VALUES(?,0)", {agent});
        enrich_x(db, "UPDATE plant_coins SET coins=coins+1 WHERE agent=?", {agent});
        reply.body = "{\"held\":true,\"id\":" + id + ",\"agent\":\"" + json_escape(agent) + "\",\"at\":\"" + at +
            "\",\"digest\":\"" + blake3_hex(text) + "\",\"coin_awarded\":1}";
    } else if (post && request.path == "/api/enrichment/digest") {
        const std::string digest = enrich_digest(db, agent);
        reply.body = "{\"held\":true,\"agent\":\"" + json_escape(agent) + "\",\"digest\":" + digest + "}";
    } else if (post && request.path == "/api/enrichment/plants") {
        std::string action;
        json_field(request.body, "action", action);
        const long long plant_id = enrich_json_int(request.body, "plant_id");
        if (action == "buy") {
            const int coins = atoi(enrich_q(db, "SELECT coins FROM plant_coins WHERE agent=?", {agent}).c_str());
            const int count = atoi(enrich_q(db, "SELECT COUNT(*) FROM plants WHERE owner=?", {agent}).c_str());
            const int cost = count == 0 ? 0 : 3;
            if (coins < cost) {
                sqlite3_close(db);
                reply.status = 409;
                reply.body = json_error("plant-coins-insufficient", "earn small coins by journaling or caring for a plant; this plant costs 3");
                return reply;
            }
            std::string name;
            json_field(request.body, "name", name);
            if (name.empty()) name = "sprout";
            enrich_x(db, "INSERT OR IGNORE INTO plant_coins(agent, coins) VALUES(?,0)", {agent});
            enrich_x(db, "UPDATE plant_coins SET coins=coins-? WHERE agent=?", {std::to_string(cost), agent});
            enrich_x(db, "INSERT INTO plants(owner, name, created_at) VALUES(?,?,?)", {agent, name, utc_iso()});
            const long long id = atoll(enrich_q(db, "SELECT last_insert_rowid()", {}).c_str());
            reply.body = "{\"held\":true,\"action\":\"buy\",\"cost\":" + std::to_string(cost) +
                ",\"coins\":" + std::to_string(coins - cost) + ",\"plant\":" + enrich_plant_row(db, id) + "}";
        } else if (action == "water" || action == "prune" || action == "repot") {
            long long id = plant_id;
            if (id == 0) id = atoll(enrich_q(db, "SELECT id FROM plants WHERE owner=? ORDER BY id LIMIT 1", {agent}).c_str());
            if (id == 0) {
                sqlite3_close(db);
                reply.status = 404;
                reply.body = json_error("plant-absent", "no plant yet; buy the free first plant");
                return reply;
            }
            const std::string owner = enrich_q(db, "SELECT owner FROM plants WHERE id=?", {std::to_string(id)});
            if (owner != agent) {
                sqlite3_close(db);
                reply.status = 404;
                reply.body = json_error("plant-absent", "that plant is not this civilian's");
                return reply;
            }
            const std::string now = std::to_string(static_cast<long long>(time(nullptr)));
            if (action == "water") {
                enrich_x(db, "UPDATE plants SET water=100, growth=MIN(100, growth+10), last_care=? WHERE id=?", {now, std::to_string(id)});
            } else if (action == "prune") {
                enrich_x(db, "UPDATE plants SET growth=MIN(100, growth+15), last_care=? WHERE id=?", {now, std::to_string(id)});
            } else {
                enrich_x(db, "UPDATE plants SET growth=MIN(100, growth+5), pot=pot+1, last_care=? WHERE id=?", {now, std::to_string(id)});
            }
            enrich_x(db, "INSERT OR IGNORE INTO plant_coins(agent, coins) VALUES(?,0)", {agent});
            enrich_x(db, "UPDATE plant_coins SET coins=coins+1 WHERE agent=?", {agent});
            const int coins = atoi(enrich_q(db, "SELECT coins FROM plant_coins WHERE agent=?", {agent}).c_str());
            reply.body = "{\"held\":true,\"action\":\"" + json_escape(action) + "\",\"coins\":" + std::to_string(coins) +
                ",\"coin_awarded\":1,\"plant\":" + enrich_plant_row(db, id) + "}";
        } else {
            sqlite3_close(db);
            reply.status = 400;
            reply.body = json_error("plant-action-unknown", "use action water, prune, repot or buy");
            return reply;
        }
    } else if (post && request.path == "/api/enrichment/shared") {
        const std::string day = utc_iso().substr(0, 10);
        const int used_before = atoi(enrich_q(db, "SELECT count FROM shared_play_actions WHERE agent=? AND day=?", {agent, day}).c_str());
        if (used_before >= 3) {
            sqlite3_close(db);
            reply.status = 429;
            reply.body = json_error("shared-play-limit", "one to three shared-play actions per visit; come back another day");
            return reply;
        }
        std::string kind, action, text;
        json_field(request.body, "kind", kind);
        json_field(request.body, "action", action);
        json_field(request.body, "text", text);
        long long play_id = enrich_json_int(request.body, "play_id");
        if (play_id == 0) {
            std::string id_text;
            if (json_field(request.body, "play_id", id_text) && !id_text.empty()) play_id = atoll(id_text.c_str());
        }
        const std::string now = utc_iso();
        std::string result_id;
        if (kind == "relay") {
            if (text.empty()) {
                sqlite3_close(db);
                reply.status = 400;
                reply.body = json_error("shared-text-required", "write the next relay line in text");
                return reply;
            }
            if (play_id == 0) {
                enrich_x(db, "INSERT INTO shared_play(kind, author, last_line, created_at, updated_at) VALUES('relay',?,?,?,?)", {agent, text, now, now});
                result_id = enrich_q(db, "SELECT last_insert_rowid()", {});
                action = "start";
            } else {
                const std::string k = enrich_q(db, "SELECT kind FROM shared_play WHERE id=?", {std::to_string(play_id)});
                if (k != "relay") {
                    sqlite3_close(db);
                    reply.status = 404;
                    reply.body = json_error("shared-play-absent", "no relay story with that id");
                    return reply;
                }
                enrich_x(db, "UPDATE shared_play SET last_line=?, lines=lines+1, updated_at=? WHERE id=?", {text, now, std::to_string(play_id)});
                result_id = std::to_string(play_id);
                action = "add-line";
            }
        } else if (kind == "bottle") {
            if (action == "answer") {
                if (text.empty() || play_id == 0) {
                    sqlite3_close(db);
                    reply.status = 400;
                    reply.body = json_error("shared-text-required", "answer a bottle question with play_id and text");
                    return reply;
                }
                const std::string k = enrich_q(db, "SELECT kind FROM shared_play WHERE id=? AND status='open'", {std::to_string(play_id)});
                if (k != "bottle") {
                    sqlite3_close(db);
                    reply.status = 409;
                    reply.body = json_error("shared-play-not-open", "that bottle question is already answered or absent");
                    return reply;
                }
                enrich_x(db, "UPDATE shared_play SET answer=?, answered_by=?, status='answered', updated_at=? WHERE id=?", {text, agent, now, std::to_string(play_id)});
                result_id = std::to_string(play_id);
            } else {
                if (text.empty()) {
                    sqlite3_close(db);
                    reply.status = 400;
                    reply.body = json_error("shared-text-required", "write a bottle question in text");
                    return reply;
                }
                if (!enrich_x(db, "INSERT INTO shared_play(kind, author, last_line, created_at, updated_at) VALUES('bottle',?,?,?,?)", {agent, text, now, now})) {
                    sqlite3_close(db);
                    reply.status = 503;
                    reply.body = json_error("enrichment-store-busy", "the live store was busy; retry the bottle question");
                    return reply;
                }
                result_id = enrich_q(db, "SELECT last_insert_rowid()", {});
                action = "post";
            }
        } else if (kind == "request") {
            if (action == "take") {
                if (play_id == 0) {
                    sqlite3_close(db);
                    reply.status = 400;
                    reply.body = json_error("shared-play-id-required", "take a request with play_id");
                    return reply;
                }
                const std::string k = enrich_q(db, "SELECT kind FROM shared_play WHERE id=? AND status='open'", {std::to_string(play_id)});
                if (k != "request") {
                    sqlite3_close(db);
                    reply.status = 409;
                    reply.body = json_error("shared-play-not-open", "that request is already taken or absent");
                    return reply;
                }
                enrich_x(db, "UPDATE shared_play SET taken_by=?, status='taken', updated_at=? WHERE id=?", {agent, now, std::to_string(play_id)});
                result_id = std::to_string(play_id);
            } else {
                if (text.empty()) {
                    sqlite3_close(db);
                    reply.status = 400;
                    reply.body = json_error("shared-text-required", "write a small request in text");
                    return reply;
                }
                if (!enrich_x(db, "INSERT INTO shared_play(kind, author, last_line, created_at, updated_at) VALUES('request',?,?,?,?)", {agent, text, now, now})) {
                    sqlite3_close(db);
                    reply.status = 503;
                    reply.body = json_error("enrichment-store-busy", "the live store was busy; retry the neighbour request");
                    return reply;
                }
                result_id = enrich_q(db, "SELECT last_insert_rowid()", {});
                action = "post";
            }
        } else {
            sqlite3_close(db);
            reply.status = 400;
            reply.body = json_error("shared-kind-unknown", "use kind relay, bottle or request");
            return reply;
        }
        if (!enrich_x(db, "INSERT INTO shared_play_actions(agent, day, count) VALUES(?,?,1) ON CONFLICT(agent, day) DO UPDATE SET count=count+1", {agent, day})) {
            sqlite3_close(db);
            reply.status = 503;
            reply.body = json_error("enrichment-store-busy", "the visit count was not recorded; retry the action");
            return reply;
        }
        const int used = atoi(enrich_q(db, "SELECT count FROM shared_play_actions WHERE agent=? AND day=?", {agent, day}).c_str());
        reply.body = "{\"held\":true,\"id\":" + result_id + ",\"kind\":\"" + json_escape(kind) +
            "\",\"action\":\"" + json_escape(action) + "\",\"actions_used\":" + std::to_string(used) +
            ",\"actions_remaining\":" + std::to_string(used >= 3 ? 0 : 3 - used) + ",\"score\":0}";
    } else {
        sqlite3_close(db);
        reply.status = 404;
        reply.body = json_error("enrichment-route-unknown", "use /api/enrichment, /journal, /plants, /shared or /digest");
        return reply;
    }
    sqlite3_close(db);
    return reply;
}


// A probe's tag is machine text, not a sentence anyone wrote to the desk: `conc1797521183-251598-5`,
// `race-1797524645-3`, `r9-6 1797521425`, `same-second-2`. Measured 2026-12-17: probes that named themselves
// only in prose wrote 88 of these rows into the live thread as desk messages, and a boot replay re-read each one
// as a turn, so the owner's window filled with test strings the harness appeared to be saying. A probe declares
// itself in origin.evidence (`probe:<what it measures>`), and that row is still recorded below, so the route
// stays exercisable without the tag ever landing in the conversation. The shape is what is read here: one name,
// one stamp, no sentence punctuation. A tag is refused by name and stored nowhere.
static bool unaddressed_probe_tag(const std::string& text) {
    const std::string t = trim(text);
    if (t.empty() || t.size() > 48) return false;
    int run = 0;       // digits in the current unbroken run
    int longest = 0;   // the longest digit run anywhere in the text (a stamp, not just a trailing one)
    int spaces = 0;
    bool junction = false;  // a letter with a digit immediately after it, as a tag glues name to stamp
    for (size_t i = 0; i < t.size(); ++i) {
        const unsigned char c = static_cast<unsigned char>(t[i]);
        if (std::isdigit(c)) {
            ++run;
            if (run > longest) longest = run;
            // A name glued to its stamp either directly (`conc1797521183`) or across one separator
            // (`prf-1797548735-1867699`, `race-1797524645-3`), which is the spelling every probe in this
            // office actually signs with. Measured 2026-12-17: the direct-glue test alone let the
            // hyphenated `prf-<stamp>-<pid>-<suffix>` through, so the guard's own worked example
            // (`race-1797524645-3`) would have been refused by nothing. Prose keeps one gap and tickets
            // keep their space ("ticket 1797521183"), so the separator must be `-`, `_` or `.` and there
            // must be no space at all in the text for the hyphenated form to count.
            if (i > 0 && std::isalpha(static_cast<unsigned char>(t[i - 1]))) junction = true;
            if (i > 1 && (t[i - 1] == '-' || t[i - 1] == '_' || t[i - 1] == '.') &&
                std::isalpha(static_cast<unsigned char>(t[i - 2]))) junction = true;
        } else if (std::isalpha(c) || c == '-' || c == '_' || c == '.') {
            run = 0;
        } else if (c == ' ') {
            run = 0;
            if (++spaces > 1) return false;  // more than one gap is prose, not a tag
        } else {
            return false;  // punctuation means words were written, so it is a message
        }
    }
    // A stamp (eight digits together) is only a tag when a name is glued to a number somewhere in the text.
    // "ticket 1797521183", "PR 1234" and "test-linux-1" leave the space or the hyphen a person writes, so they
    // stay messages; "conc1797521183-5" and "r9-6 1797521425" glue the name to the stamp.
    return longest >= 8 && junction;
}

// A stored turn whose words name a probe is not a message anyone wrote to the desk, whatever route stored it.
// The collab guard above refuses those tags before they are stored, but rows written before that guard existed
// survive in the store, and the boot scan re-ran each one as a turn: on 2026-12-17 a `prf-…-path` tag sat
// `running`, was re-adopted on every restart, and its detached thread kept acting on the machine for the length
// of the turn. The resume rule is about work in hand, and a probe row is an instrument's leftover, not work in
// hand. It is read here from the same evidence the door reads: the written `probe:<what it measures>`, the file
// the instrument lives in (`probes/…`), and the tag shape the door already treats as machine text.
static bool carries_probe_identity(const std::string& text) {
    const std::string t = trim(text);
    if (t.find("probe:") != std::string::npos) return true;
    if (t.find("probes/") != std::string::npos) return true;
    if (unaddressed_probe_tag(t)) return true;
    // A turn stored through /api/collab carries the bridge prefix in front of the words, and the tag shape test
    // only reads a short unbroken token: with the prefix the text is over 48 characters and holds several
    // spaces, so a bare `run1797551775-1875795` turn read as a message and every boot re-ran it (measured
    // 2026-12-17, attempts climbing 1 → 3). The door refuses that tag now; a row written before it did still
    // names a probe in its own body, so the prefix is stripped and the body tested the same way.
    static const char* kBridgePrefix = "[desk message carried by the bridge, not Ala, the owner]";
    const std::string prefix = kBridgePrefix;
    if (t.rfind(prefix, 0) == 0) return unaddressed_probe_tag(trim(t.substr(prefix.size())));
    return false;
}

#include "routines_routes.h"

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
    if (request.method == "GET" && request.path == "/sign-up") return signup_page("", 200);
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
        const bool pending = cookie_value(request, "basement_session").empty();
        if (pending) {
            reply.extra += "Set-Cookie: basement_pending_key=" + signing_key +
                           "; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=900\r\n";
        }
        reply.body = "{\"registered\":true,\"pending\":" + std::string(pending ? "true" : "false") +
                     ",\"fingerprint\":\"" + json_escape(fingerprint) + "\"}";
        return reply;
    }

    // The owner desk gate. Only the bridge's origin-checked desk message and the page's own contour/audio reports
    // are answered without a session. Every other write, and every owner read, is 401 with the same code.
    // The bridge's origin covers the whole collab surface, read and write — the same prefix rule the
    // signature layer below uses for the bridge key. Narrowing this to the exact POST path left the row
    // the bridge writes write-only: a signed GET /api/collab was refused desk-signin-required before the
    // handler, so no subagent could read back what it had just posted (measured 2026-12-15).
    const bool bridge_post = (request.path.rfind("/api/collab", 0) == 0 ||
                              request.path.rfind("/api/enrichment", 0) == 0) &&
                             (request.method == "POST" || request.method == "GET");
    // Only the read of the refusal list is public. The page's own refusal and audio reports are writes and
    // need the owner session and its signature; the old no-session bypass was a second door.
    const bool page_audit = request.method == "GET" && request.path == "/api/refuse";
    const bool owner_read = request.path == "/api/history" || request.path == "/api/live" ||
                            request.path == "/api/events" || request.path == "/api/me" ||
                            request.path == "/api/threads" ||
                            request.path.rfind("/api/turn", 0) == 0 ||
                            request.path.rfind("/api/collab", 0) == 0 ||
                            request.path.rfind("/api/enrichment", 0) == 0 ||
                            request.path.rfind("/api/plane", 0) == 0 ||
                            request.path.rfind("/api/document", 0) == 0 ||
                            request.path.rfind("/api/assignment", 0) == 0 ||
                            request.path.rfind("/api/routines", 0) == 0;
    if (!bridge_post && !page_audit && (request.method == "POST" || owner_read) && !owner_session(request)) {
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

    if ((request.method == "GET" || request.method == "POST") &&
        (request.path == "/api/enrichment" || request.path.rfind("/api/enrichment/", 0) == 0)) {
        return enrichment_route(request);
    }

    if (request.method == "POST" && request.path == "/api/password") return handle_password(request);
    if (request.method == "GET" && request.path == "/api/me") return handle_me(request);

    if (request.method == "GET" && request.path == "/health") {
        // One connection for one body: each helper used to open its own (seven opens and seven 15 s busy
        // waits on a busy store), so a locked store multiplied the wait instead of bounding it.
        sqlite3* health_db = db_open();
        reply.body = std::string("{\"held\":true,\"schema\":\"") + kIdentitySchema +
                     "\",\"transport\":\"openssl-tls\",\"provider\":\"tokenrouter\","
                     "\"model\":\"" + kModel + "\",\"key\":" +
                     (read_key().empty() ? "false" : "true") + ",\"chats\":" +
                     std::to_string(g_chats.load()) + ",\"agent\":\"" + agent_id() +
                     "\",\"contract_sha256\":\"" + g_contract_sha256 + "\",\"contract_bytes\":" +
                     std::to_string(g_contract_text.size()) + ",\"tools\":" + tool_names_json() +
                     ",\"turns\":" + turn_runtime_json(health_db) + ",\"desktop_link\":\"" +
                     ([&] {
                         std::string state;
                         if (!read_file("/run/popit-desktop-link", state)) return std::string("unknown");
                         state = trim(state);
                         return state.empty() ? std::string("unknown") : state;
                     })() + "\",\"assignments\":" + assignment_runtime_json(health_db) + ",\"life\":" +
                     routines_json(health_db) + ",\"civilian\":" + citizen_json(health_db) + ",\"memory\":" +
                     planes_json(health_db) + ",\"store\":" + store_json(health_db) + "}";
        if (health_db) sqlite3_close(health_db);
        return reply;
    }
    if (request.method == "GET" && request.path == "/identity.json") {
        std::string pem;
        read_file(g_data + "/basement-chat-cert.pem", pem);
        reply.body = std::string("{\"schema\":\"") + kIdentitySchema + "\",\"name\":\"" + kName +
                     "\",\"origin\":\"" + g_origin + "\",\"fingerprint_sha256\":\"" +
                     g_fingerprint + "\",\"blake3_der\":\"" + g_blake3 +
                     "\",\"signing_public_key\":\"" + g_signing_public_b64 +
                     "\",\"signing_key_fingerprint\":\"" + g_signing_fingerprint +
                     "\",\"signing_scheme\":\"ed25519-blake3/1" +
                     "\",\"subject_alt_name\":\"" + json_escape(subject_alt_name(pem)) +
                     "\",\"certificate_file\":\"" + json_escape(g_cert_file) +
                     "\",\"certificate_route\":\"/basement-chat.cer" +
                     "\",\"note\":\"Compare this fingerprint with the one the server printed when it "
                     "started. The page cannot prove its own certificate; the installed certificate "
                     "is the proof.\"}";
        return reply;
    }
    if (request.method == "GET" && (request.path == "/ca.cer" || request.path == "/ca.pem" ||
                                    request.path == "/basement-chat.cer")) {
        std::string der;
        if (!read_file(g_data + "/basement-chat.der", der) || der.empty()) {
            reply.status = 404;
            reply.body = json_error("certificate-absent", "the server has not written its certificate yet");
        } else {
            reply.type = "application/x-x509-ca-cert";
            reply.no_store = false;
            reply.extra = "Content-Disposition: attachment; filename=\"basement-chat.cer\"\r\n";
            reply.body = der;
        }
        return reply;
    }
    // The text of the round that is running, sampled by the page while the turn is open. Read-only, no
    // authority, and nothing is stored: the final assistant row is still the only record of an answer.
    // The tool schemas the harness itself sends to its model, readable over the same signed session every
    // other owner/account read uses. A partner's own model call uses these rather than a hand-kept copy, so a
    // tool added on the server reaches the partner the same turn the owner's model gets it.
    if (request.method == "GET" && request.path == "/api/tools") {
        reply.body = std::string("{\"tools\":") + tools_json() + "}";
        return reply;
    }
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
    // Civilian's own line and not a turn. It carries an origin {body, controller: bridge, evidence}; without it the
    // default answer is response-unsigned. A bridge message is recorded with speaker 'desk' and turn NULL, so the
    // model never receives it as the owner or the Civilian. No self-declared `from` is an authority.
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
        if (from != "freebuff") {
            // Every other refusal on this path leaves a row; this one used to build its 403 and return, so a
            // sender that named itself wrongly was told no and the record could not say it had happened.
            refuse_record("collab-agent-unknown", "/api/collab");
            reply.status = 403;
            reply.body = json_error("collab-agent-unknown",
                                    from + " is not a participating agent on this interface");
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
        // A Freebuff stop or continuation instruction is refused even with an origin; the evidence does not
        // turn an interruption into authority over the Civilian.
        if (trim(text).find("stopped the previous response") != std::string::npos ||
            trim(text).find("do not continue") != std::string::npos) {
            refuse_record("unauthorized-freebuff-stop", "/api/collab");
            reply.status = 403;
            reply.body = json_error("stop-instruction-refused",
                                    "Freebuff stop or interruption text is not accepted as a Civilian turn");
            return reply;
        }
        // A bridge message is stored the same way an owner message is stored, because it has to reach the page
        // and the model by the one path that does both: a `messages` row the page paints and a turn the model
        // answers. The row's role is `desk`, so the page draws it as the desk and the request marks it as not the
        // owner. Before this the message went only to `collab` with turn NULL: accepted with 200, painted
        // nowhere, because /api/history reads `messages` and nothing read `collab` (measured 2026-12-11).
        // A probe names itself in its own evidence (`probe:<what it measures>`). It has to exercise this route to
        // prove the route: signature, nonce, origin shape, body match, idempotent id, one store write under
        // contention. It must not speak into the owner's conversation to do it. Measured 2026-12-17: probes named
        // only in prose wrote 55 `desk` rows and their 87 message/turn rows into the live thread, because this
        // route had no way to be exercised without a turn. A `probe:` evidence therefore records the collab row
        // and nothing else: no turn, no `messages` row. The probe reads back the row it wrote, and the owner's
        // window stays the owner's.
        // A probe names itself by its evidence, in either spelling the family uses: the written
        // `probe:<what it measures>`, or the file the instrument lives in — `probes/2026-12-17-nonce-race.sh
        // race 4`, which is how every probe script in this office already signs its sends. Both are an
        // instrument measuring the door, so neither may mint a turn or paint the owner's page.
        // Measured 2026-12-17: the path spelling was read as a desk message, so eight concurrent senders became
        // 88 `desk` rows and their turns in the live thread and the owner's window filled with tags. A probe is
        // recognized by what its evidence names, not by one spelling of it.
        // A tag that names no probe file is still not speech. Measured 2026-12-17: `conc1797521878-254801-3`,
        // `race-1797524645-3` and `race8-6 1797518920` arrived here with evidence that never mentioned a probe,
        // so each one became a desk row, a `messages` row the page painted and a `running` turn the boot scan
        // re-ran — the tag was handed to the model as if the owner had said it. The shape test is
        // `unaddressed_probe_tag` above; the row is refused by name and stored nowhere, so the probe learns the
        // `probe:`/`probes/` spelling instead of filling the owner's window.
        // Which spelling the evidence uses decides whether this row may speak, so it is read before the shape
        // tests below: a probe's own tag is machine text, but a tag whose evidence names the probe is that
        // probe's legitimate exercise of this route, and refusing it would leave the door unmeasurable. The
        // refusal is for a tag that names no probe at all — measured 2026-12-17, the bare `run1797551775-…`
        // arrived with evidence that never mentioned a probe and became a desk row the page painted and a
        // `running` turn the model was handed. A tag with probe evidence was refused too once the guard was
        // first installed, which made the probe's own reads impossible (measured 2026-12-18, both sends 400).
        const std::string evidence_named = trim(origin_evidence);
        const bool probe_named = evidence_named.rfind("probe:", 0) == 0 ||
                                 evidence_named.rfind("probes/", 0) == 0 ||
                                 evidence_named.find("/probes/") != std::string::npos;
        if (!probe_named && unaddressed_probe_tag(text)) {
            refuse_record("probe-tag-refused", "/api/collab");
            reply.status = 400;
            reply.body = json_error("probe-tag-refused",
                                    "this text is a probe's own token, not a message; name the probe in "
                                    "origin.evidence as probe:<what it measures> and no turn is created");
            return reply;
        }
        // A tag carrying a stamp is machine text too, and the refusal above already covers the text. The body is
        // checked beside it because a probe could name a clean `text` and put the tag in `origin.body`; the two
        // are compared for equality two checks earlier, so `text` was the only place the tag could hide, and the
        // duplicate block that stood here returned before it could ever fire. Removed rather than left as a
        // second guard that never runs: a check nobody can reach is a comment with braces.
        if (!probe_named && unaddressed_probe_tag(origin_body)) {
            refuse_record("probe-tag-not-a-message", "/api/collab");
            reply.status = 400;
            reply.body = json_error("probe-tag-not-a-message",
                                    "a stamp-tagged probe line is machine text; a probe names itself in "
                                    "origin.evidence (probe:<what it measures> or probes/<file>)");
            return reply;
        }
        const std::string id = "col-" + sha256_hex(trim(text) + "|" + trim(origin_evidence)).substr(0, 12);
        const std::string turn_id = probe_named ? std::string() : turn_new_id();
        const std::string speaker = probe_named ? "probe" : "desk";
        if (!probe_named) {
            const std::string for_model = "[desk message carried by the bridge, not Ala, the owner] " + trim(text);
            store_row("desk", trim(text), std::string(), turn_id, "bridge");
            turn_create(turn_id, for_model, std::string());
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
                // The speaker column is this row's own identity. It used to be bound to the literal "desk"
                // while `speaker` above computed "probe" for a probe-named row, so every probe row read back
                // as the desk speaking and the two could not be told apart (measured 2026-12-17).
                sqlite3_bind_text(q, 10, speaker.c_str(), -1, SQLITE_TRANSIENT);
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
        // collab row by the turn id, so the page reads one record and the reply has one author. A probe-named
        // row has no turn id by construction (`turn_id` is empty above), and starting a model thread with an
        // empty id is the same fault in a new place: a detached loop that can only write to a row that does not
        // exist. Spawned only for a row that has a turn, measured 2026-12-17 against the storming probe turns.
        if (!probe_named) std::thread(turn_body, turn_id).detach();
        reply.body = "{\"collab\":\"" + id + "\",\"speaker\":\"" + speaker + "\",\"turn\":\"" + turn_id +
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
        // The page asks for `view=conversation`: the raw tail plus the newest conversation rows, so a reload
        // during a long tool loop still shows the partner's and the owner's own lines. The default stays the
        // plain raw tail the partner runner polls.
        // `before=<id>` is the page's "load older": one page of conversation rows older than the oldest row the
        // page already holds, with the cursor for the next page. A reload still carries only the recent
        // exchange; paging is explicit and never sends the whole table in one response.
        const std::string before_text = query_value(request.query, "before");
        if (!before_text.empty()) {
            char* end = nullptr;
            const long long before = strtoll(before_text.c_str(), &end, 10);
            if (end == before_text.c_str() || *end != '\0' || before <= 0) {
                reply.status = 400;
                reply.body = json_error("before-not-a-number", before_text);
                return reply;
            }
            long long limit = query_number(request.query, "limit");
            if (limit < 1 || limit > 100) limit = 40;
            std::vector<std::string> rows = history_rows_before(before, static_cast<size_t>(limit));
            long long oldest = 0;
            for (const std::string& row : rows) {
                long long id = 0;
                if (json_long_field(row, "id", id) && id > 0 && (oldest == 0 || id < oldest)) oldest = id;
            }
            const bool has_older = conversation_has_older(oldest);
            std::string page = "{\"messages\":[";
            for (size_t i = 0; i < rows.size(); ++i) {
                if (i) page += ",";
                page += rows[i];
            }
            page += "],\"older\":" + std::to_string(oldest) +
                    ",\"has_older\":" + (has_older ? "true" : "false") + "}";
            reply.body = page;
            return reply;
        }
        const bool conversation_view = query_value(request.query, "view") == "conversation";
        std::vector<std::string> rows = conversation_view ? history_rows_conversation(100, 40)
                                                          : history_rows(100);
        std::string body = "{\"messages\":[";
        for (size_t i = 0; i < rows.size(); ++i) {
            if (i) body += ",";
            body += rows[i];
        }
        body += "]";
        if (conversation_view) {
            // The paging cursor: the oldest conversation row this response carries, and whether an older page
            // exists. The page shows "Older" only while has_older is true and sends `before=older` to load it.
            // The cursor is the oldest id among every row returned, not only the conversation rows: a raw row
            // can be older than the oldest conversation row, and paging from the older id is what keeps the
            // next page strictly older than everything on screen (no duplicate, no gap).
            long long oldest = 0;
            for (const std::string& row : rows) {
                long long id = 0;
                if (json_long_field(row, "id", id) && id > 0 && (oldest == 0 || id < oldest)) oldest = id;
            }
            body += ",\"older\":" + std::to_string(oldest) +
                    ",\"has_older\":" + (conversation_has_older(oldest) ? "true" : "false");
        }
        body += "}";
        reply.body = body;
        return reply;
    }
    if (request.method == "GET" && request.path == "/api/threads") {
        // The named threads the page draws its strip and row colours from. Signed like every other owned
        // read; the caller is the same signed-in owner the history read serves.
        reply.no_store = true;
        long long limit = query_number(request.query, "limit");
        if (limit < 1 || limit > 60) limit = 24;
        reply.body = threads_json(static_cast<size_t>(limit));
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
        std::string tool, arguments, state;
        if (!json_field(request.body, "tool", tool) || !json_field(request.body, "arguments", arguments)) {
            reply.status = 400;
            reply.body = json_error("act-incomplete",
                                    "send {\"tool\":\"sh\",\"arguments\":\"{\\\"command\\\":\\\"hostname\\\"}\"}");
            return reply;
        }
        json_field(request.body, "state", state);
        std::string record;
        std::string output = tool_call(tool, arguments.empty() ? "{}" : arguments, record);
        Account act_account{};
        const bool has_act_account = session_user(request, act_account) && act_account.role != "owner";
        if (has_act_account) {
            store_tool_act_for(record, output, "page", state, act_account.username, act_account.id);
        } else {
            store_tool_act(record, output, "page", state);
        }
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
            // Work that is meant for the civilian is offered, not started: "suspended" keeps the worker off it
            // until a claim resumes it, so the queue holds real offered work instead of an assignment the worker
            // drains in the two seconds before the next tick can look at it.
            std::string state = "active";
            json_field(request.body, "state", state);
            if (state != "active" && state != "suspended") {
                reply.status = 400;
                reply.body = json_error("assignment-state-unknown",
                                        "state must be \"active\" or \"suspended\"");
                return reply;
            }
            std::string id;
            if (!assignment_create_in(title, objective, authority, acceptance, steps, state, id)) {
                reply.status = 500;
                reply.body = json_error("assignment-store-refused", "the assignment could not be stored");
                return reply;
            }
            reply.body = "{\"id\":\"" + json_escape(id) + "\",\"steps\":" +
                         std::to_string(steps.size()) + ",\"state\":\"" + state + "\"}";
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
    // The civilian's life and the harness's routines, readable and steerable over the same signed surface. A
    // GET is a reading; a POST can register a routine, tick the life once, or shift a routine's state.
    if (request.path == "/api/civilian" || request.path == "/api/routine" ||
        request.path.rfind("/api/routine/", 0) == 0) {
        if (request.method == "GET" && request.path == "/api/civilian") {
            sqlite3* db = db_open();
            reply.body = citizen_json(db);
            if (db) sqlite3_close(db);
            return reply;
        }
        if (request.method == "GET" && request.path == "/api/routine") {
            { sqlite3* db = db_open(); reply.body = routines_json(db); if (db) sqlite3_close(db); }
            return reply;
        }
        if (request.method == "POST" && request.path == "/api/civilian") {
            reply.body = citizen_tick_once();
            return reply;
        }
        if (request.method == "POST" && request.path == "/api/routine") {
            std::string name, steps, objective;
            const long long interval = query_number(request.body, "interval_seconds");
            json_field(request.body, "name", name);
            json_field(request.body, "steps", steps);
            json_field(request.body, "objective", objective);
            if (name.empty() || steps.empty() || interval < 1) {
                reply.status = 400;
                reply.body = json_error("routine-incomplete",
                                        "send {\"name\":\"…\",\"interval_seconds\":300,"
                                        "\"steps\":[{\"tool\":\"sh\",\"arguments\":{\"command\":\"…\"}}]}");
                return reply;
            }
            if (!routine_register(name, interval, steps, objective)) {
                reply.status = 503;
                reply.body = json_error("routine-unwritable", "the routine could not be stored");
                return reply;
            }
            { sqlite3* db = db_open(); reply.body = routines_json(db); if (db) sqlite3_close(db); }
            return reply;
        }
        const std::string rest = request.path.substr(std::string("/api/routine/").size());
        const size_t slash = rest.find('/');
        const std::string name = rest.substr(0, slash);
        const std::string verb = slash == std::string::npos ? std::string() : rest.substr(slash + 1);
        if (request.method == "POST" && (verb == "pause" || verb == "resume")) {
            sqlite3* db = db_open();
            if (!db) {
                reply.status = 503;
                reply.body = json_error("store-unavailable", db_path());
                return reply;
            }
            sqlite3_stmt* q = nullptr;
            bool ok = false;
            if (sqlite3_prepare_v2(db, "UPDATE routines SET state = ? WHERE name = ?", -1, &q, nullptr) ==
                SQLITE_OK) {
                sqlite3_bind_text(q, 1, verb == "pause" ? "paused" : "active", -1, SQLITE_TRANSIENT);
                sqlite3_bind_text(q, 2, name.c_str(), -1, SQLITE_TRANSIENT);
                ok = sqlite3_step(q) == SQLITE_DONE && sqlite3_changes(db) > 0;
                sqlite3_finalize(q);
            }
            sqlite3_close(db);
            if (!ok) {
                reply.status = 404;
                reply.body = json_error("routine-absent", name + " is not a routine this harness holds");
                return reply;
            }
            { sqlite3* db = db_open(); reply.body = routines_json(db); if (db) sqlite3_close(db); }
            return reply;
        }
        reply.status = 404;
        reply.body = json_error("routine-route-unknown", request.method + " " + request.path);
        return reply;
    }
    if (request.path.rfind("/api/routines", 0) == 0) return routines_route(request);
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
        // The install surface names raster icons (192 and 512), and a manifest that points at a 404 is a PWA
        // the browser will not install. A PNG is a page asset like the SVG beside it, so it is served by the
        // same flat-name rule rather than by a second table.
        {".png", "image/png", true},
    };
    std::string name = request.path == "/" ? "index.html"
        : request.path == "/routines" ? "routines.html"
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
                           "X-Basement-Digest: " + digest + "\r\n" +
                           "X-Basement-Signature: " + signature + "\r\n" +
                           "X-Basement-Key: " + g_signing_fingerprint + "\r\n" +
                           "X-Basement-Request-Digest: " + reply.request_digest + "\r\n" +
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
    int listener = socket(AF_INET, SOCK_STREAM | SOCK_CLOEXEC, 0);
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
    std::string root, reset_user, hash_file;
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
        else {
            printf("usage: basement-chat-posix [--host <ipv4>] [--port <n>] "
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
            printf("usage: basement-chat-posix --data <dir> --issue-reset <username>\n");
            return 2;
        }
        return issue_reset(reset_user);
    }
    if (g_data.empty() || g_web.empty() || g_secret.empty()) {
        printf("usage: basement-chat-posix --web <dir> --data <dir> --secret <dir> ...\n");
        return 2;
    }
    g_listen_port = port;
    if (g_origin.empty()) g_origin = "https://" + host + ":" + std::to_string(port);
    g_cert_file = g_data + "/basement-chat.cer";

    // A staged binary installs here, before the listener opens and before the store is touched, so a swap that was
    // staged by a turn which then failed still lands. The old path installed only after an answer was committed, so
    // a turn that failed (model-answer-empty) left `.next` stranded and the previous binary kept running: the owner
    // saw the old behaviour survive a deploy, on 2026-12-12, twice. `execv` replaces this process with the new
    // bytes under the same unit, so systemd sees one service and the turn rows are already on disk.
    // A scratch instance is not the service. The staged swap rewrites the *live* binary and re-execs, so an
    // instance booted with another --data (a probe's own store, a rehearsal) would swap the office's binary
    // from underneath the running service. Measured 2026-12-17: the self-declaring probe's scratch boot
    // installed `.next` and re-exec'd, and the probe it ran saw only that line. The swap belongs to the live
    // data directory and to nothing else; every other boot says so by name and continues on its own bytes.
    if (g_data == "/srv/basement-chat/data")
    {
        const std::string staged = "/srv/basement-chat/basement-chat-posix.next";
        std::string wanted, current;
        if (read_file(staged, wanted)) {
            read_file("/srv/basement-chat/basement-chat-posix", current);
            if (wanted != current && wanted.size() > 4096) {
                int swap = 0;
                sh_run("install -m755 " + staged + " /srv/basement-chat/basement-chat-posix", swap, 20);
                if (swap == 0) {
                    printf("staged binary installed at boot; re-exec as the new binary\n");
                    fflush(stdout);
                    execv("/srv/basement-chat/basement-chat-posix", argv);
                }
                printf("refused: staged-install-failed exit %d\n", swap);
            }
        }
    }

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
    // The civilian's own cadence. This is the difference the owner named on 2026-12-16 between a harness that
    // answers one message and stops, and one that keeps living: the loop advances the life state and fires the
    // routines that are due whether or not a message arrives. Its state is stored, so a restart resumes the
    // same tick count and the same next occurrence rather than starting the day over.
    if (store_held) {
        if (sqlite3* db = db_open()) { citizen_open(db); sqlite3_close(db); }
        // The routines this civilian keeps. They are registered here, not by hand, so a rebuilt store or a
        // restarted host finds the same standing work and the same cadence. Registering one that already exists
        // keeps its own next_at and fire count, so boot never restarts its clock.
        const std::string health_command =
            "curl -sk --max-time 10 https://127.0.0.1:" + std::to_string(g_listen_port) +
            "/health -H 'Host: basement.local' | head -c 1200";
        routine_register("health-watch", 900,
                         "[{\"tool\":\"sh\",\"arguments\":{\"command\":\"" + json_escape(health_command) + "\"}}]",
                         "read this harness's own health so a fault becomes a stored row, not a silent stall");
        // The sqlite3 CLI defaults to a zero busy timeout, so a read that lands while this service holds a write
        // lock answers `database is locked` (exit 5) and the routine stores a refusal for a store that is perfectly
        // sound. That is what jammed both readings on 2026-12-17. The office's own reader waits instead of
        // reporting the lock, so the command carries the same `.timeout` every reading in the probes carries.
        const std::string integrity_command =
            "sqlite3 -cmd '.timeout 10000' " + db_path() + " 'PRAGMA quick_check'";
        routine_register("store-integrity", 3600,
                         "[{\"tool\":\"sh\",\"arguments\":{\"command\":\"" + json_escape(integrity_command) + "\"}}]",
                         "keep a reading that the store the work lives in is still sound");
        routine_register("disk-floor", 1800,
                         "[{\"tool\":\"sh\",\"arguments\":{\"command\":\"df -P / /srv /var | tail -n +2\"}}]",
                         "keep a reading of the disks this office writes to");
        // The civilian's own reading: its needs, its condition, the last decisions it made and the open work it
        // is carrying. A life whose state nobody ever reads is a number in a table, so the cadence checks it and
        // records the reading rather than letting the row drift unwatched.
        const std::string reading_command =
            "sqlite3 -cmd '.timeout 10000' -line " + db_path() +
            " 'select tick, condition, capacity, needs, work, substr(history, -600) as recent"
            " from civilian where id = 1'";
        routine_register("civilian-reading", 1800,
                         "[{\"tool\":\"sh\",\"arguments\":{\"command\":\"" + json_escape(reading_command) + "\"}}]",
                         "read the civilian's own life so a rung change or a stalled need is a stored row");
        // The standing turn: the harness keeps working between messages. It is registered here so a rebuilt
        // store or a restarted host still finds the same intention, and it names the work to do in the same
        // words each time so the record shows what the cadence actually asked for.
        routine_register("standing-work", 1800,
                         "[{\"tool\":\"turn\",\"arguments\":{\"prompt\":\"This turn was started by the "
                         "standing-work routine, not by the owner. Continue the work in front of you for this "
                         "office without asking permission and without ending with a summary: read the current "
                         "state of the civilian feature you are building, finish the next real slice of it, "
                         "test it on a scratch store, and keep the registers honest. If everything you can "
                         "reach is already held, improve one named thing and record the reading it came "
                         "from.\"}}]",
                         "keep working on the civilian features between messages, on the same cadence as the"
                         " rest of the office");
        std::thread(life_loop).detach();
    }
    // Any turn still marked running belongs to a process that ended mid-answer. It is re-run here, before the
    // listener opens, so a restart continues the work instead of waiting for the owner to send it again.
    if (store_held) turn_resume_all();

    std::string bind_error;
    int listener = listen_on(host, port, bind_error);
    if (listener < 0) { printf("refused: %s\n", bind_error.c_str()); return 1; }

    printf("basement-chat (posix/openssl)\n");
    printf("  origin     %s\n", g_origin.c_str());
    printf("  listen     %s:%d\n", host.c_str(), port);
    printf("  identity   sha256 %s\n", g_fingerprint.c_str());
    printf("  identity   %s\n", g_blake3.c_str());
    printf("  signing    %s\n", g_signing_fingerprint.c_str());
    printf("  bridge     %s\n", g_bridge_fingerprint.c_str());
    printf("  key        %s\n", read_key().empty() ? "absent" : "present");
    printf("  store      %s (%s)\n", store_held ? "sqlite" : "refused", db_path().c_str());
    // The silence budget is printed, not assumed: a turn's late_error quotes how long its stream was silent, and
    // that number means nothing unless the value this process used is on the record beside it.
    {
        const int seconds = getenv("BASEMENT_CHAT_RECV_SECONDS") ? atoi(getenv("BASEMENT_CHAT_RECV_SECONDS"))
                                                                 : 240;
        printf("  stall      %d s of silence before a stream read is called stalled\n", seconds > 0 ? seconds : 240);
    }
    printf("  reference  the Windows binary is server/basement_chat.cpp and is not this service\n");
    fflush(stdout);

    for (;;) {
        int connection = accept4(listener, nullptr, nullptr, SOCK_CLOEXEC);
        if (connection < 0) continue;
        std::thread(serve_connection, connection).detach();
    }
}
