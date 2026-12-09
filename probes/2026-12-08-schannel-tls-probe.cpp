// 2026-12-08 - the C/C++ TLS half, measured rather than asserted.
//
// The owner named the constraint: the HTTPS/TLS stack is the C/C++ framework half. This probe is a
// Schannel server and a Schannel client in one binary. The server makes a self-signed RSA certificate
// over a persistent user key container, terminates TLS 1.2, and answers one HTTP/1.1 GET. The client
// validates no CA (it is talking to itself), sends the request, and prints the status line.
//
// What it proves: a C TLS listener exists on this host, the handshake completes in both directions,
// application data is encrypted and decrypted, and the certificate exports as PEM for a phone to
// trust. What it does not prove: HTTP routing, auth, or the app. Those are the next probes.

#define SECURITY_WIN32
#define WIN32_LEAN_AND_MEAN
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#include <schannel.h>
#include <security.h>
#include <direct.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <chrono>
#include <string>
#include <thread>
#include <vector>

#pragma comment(lib, "ws2_32.lib")
#pragma comment(lib, "secur32.lib")
#pragma comment(lib, "crypt32.lib")
#pragma comment(lib, "advapi32.lib")
#pragma comment(lib, "bcrypt.lib")

static bool send_all(SOCKET socket, const char* data, int length) {
    int sent = 0;
    while (sent < length) {
        int wrote = send(socket, data + sent, length - sent, 0);
        if (wrote <= 0) return false;
        sent += wrote;
    }
    return true;
}

static int recv_some(SOCKET socket, std::vector<char>& into) {
    char buffer[16384];
    int got = recv(socket, buffer, sizeof(buffer), 0);
    if (got <= 0) return got;
    into.insert(into.end(), buffer, buffer + got);
    return got;
}

// A self-signed certificate over the persistent key-exchange key. The DER lives on F: and is reloaded with
// the key container attached, so the fingerprint is stable across launches. The key container is the one
// Windows-owned piece of application key material, and the register names it.
static bool save_der(PCCERT_CONTEXT certificate, const char* path) {
    DWORD length = 0;
    if (!CertSerializeCertificateStoreElement(certificate, 0, NULL, &length)) return false;
    std::vector<BYTE> der(length);
    if (!CertSerializeCertificateStoreElement(certificate, 0, der.data(), &length)) return false;
    FILE* file = fopen(path, "wb");
    if (!file) return false;
    fwrite(der.data(), 1, length, file);
    fclose(file);
    return true;
}

static PCCERT_CONTEXT load_der(const char* path, const CRYPT_KEY_PROV_INFO& key_info) {
    FILE* file = fopen(path, "rb");
    if (!file) return NULL;
    fseek(file, 0, SEEK_END);
    long length = ftell(file);
    fseek(file, 0, SEEK_SET);
    if (length <= 0) {
        fclose(file);
        return NULL;
    }
    std::vector<BYTE> der(static_cast<size_t>(length));
    size_t got = fread(der.data(), 1, der.size(), file);
    fclose(file);
    if (got != der.size()) return NULL;
    PCCERT_CONTEXT certificate =
        CertCreateCertificateContext(X509_ASN_ENCODING, der.data(), static_cast<DWORD>(der.size()));
    if (!certificate) return NULL;
    if (!CertSetCertificateContextProperty(certificate, CERT_KEY_PROV_INFO_PROP_ID, 0,
                                           const_cast<CRYPT_KEY_PROV_INFO*>(&key_info))) {
        CertFreeCertificateContext(certificate);
        return NULL;
    }
    return certificate;
}

static PCCERT_CONTEXT make_certificate(const char* der_path) {
    CRYPT_KEY_PROV_INFO key_info{};
    key_info.pwszContainerName = const_cast<LPWSTR>(L"basement-pwa-key");
    key_info.pwszProvName = NULL;
    key_info.dwProvType = PROV_RSA_FULL;
    key_info.dwKeySpec = AT_KEYEXCHANGE;
    PCCERT_CONTEXT persisted = load_der(der_path, key_info);
    if (persisted) return persisted;
    HCRYPTPROV provider = 0;
    if (!CryptAcquireContextW(&provider, L"basement-pwa-key", NULL, PROV_RSA_FULL, 0)) {
        if (!CryptAcquireContextW(&provider, L"basement-pwa-key", NULL, PROV_RSA_FULL, CRYPT_NEWKEYSET)) {
            return NULL;
        }
    }
    HCRYPTKEY key = 0;
    if (!CryptGetUserKey(provider, AT_KEYEXCHANGE, &key)) {
        if (!CryptGenKey(provider, AT_KEYEXCHANGE, (2048 << 16) | CRYPT_EXPORTABLE, &key)) {
            return NULL;
        }
    }
    // The subject must be an encoded X.500 name. A raw wide string is not one, and the self-sign call refuses it
    // with CRYPT_E_ASN1_BADTAG rather than guessing.
    DWORD name_length = 0;
    CertStrToNameW(X509_ASN_ENCODING, L"CN=basement-pwa", CERT_X500_NAME_STR, NULL, NULL,
                   &name_length, NULL);
    std::vector<BYTE> name_bytes(name_length);
    if (!CertStrToNameW(X509_ASN_ENCODING, L"CN=basement-pwa", CERT_X500_NAME_STR, NULL,
                        name_bytes.data(), &name_length, NULL)) {
        return NULL;
    }
    CERT_NAME_BLOB subject{};
    subject.cbData = name_length;
    subject.pbData = name_bytes.data();

    FILETIME now;
    GetSystemTimeAsFileTime(&now);
    ULARGE_INTEGER stamp;
    stamp.LowPart = now.dwLowDateTime;
    stamp.HighPart = now.dwHighDateTime;
    stamp.QuadPart -= 24ull * 3600ull * 10000000ull;
    FILETIME start_file;
    start_file.dwLowDateTime = stamp.LowPart;
    start_file.dwHighDateTime = stamp.HighPart;
    SYSTEMTIME start{};
    FileTimeToSystemTime(&start_file, &start);
    stamp.QuadPart += 3650ull * 24ull * 3600ull * 10000000ull;
    FILETIME end_file;
    end_file.dwLowDateTime = stamp.LowPart;
    end_file.dwHighDateTime = stamp.HighPart;
    SYSTEMTIME end{};
    FileTimeToSystemTime(&end_file, &end);

    // The key container is named explicitly. With only a provider handle the call looks for a signature key and
    // fails NTE_NO_KEY, because this container holds the key-exchange key a TLS server actually needs.
    PCCERT_CONTEXT certificate =
        CertCreateSelfSignCertificate(0, &subject, 0, &key_info, NULL, &start, &end, NULL);
    CryptReleaseContext(provider, 0);
    if (certificate) save_der(certificate, der_path);
    return certificate;
}

static bool export_pem(PCCERT_CONTEXT certificate, const char* path) {
    DWORD der_length = 0;
    if (!CertSerializeCertificateStoreElement(certificate, 0, NULL, &der_length)) return false;
    std::vector<BYTE> der(der_length);
    if (!CertSerializeCertificateStoreElement(certificate, 0, der.data(), &der_length)) return false;
    DWORD text_length = 0;
    if (!CryptBinaryToStringA(der.data(), der_length, CRYPT_STRING_BASE64, NULL, &text_length)) return false;
    std::string text(text_length, '\0');
    if (!CryptBinaryToStringA(der.data(), der_length, CRYPT_STRING_BASE64, text.data(), &text_length)) return false;
    std::string pem = "-----BEGIN CERTIFICATE-----\r\n" + text + "-----END CERTIFICATE-----\r\n";
    FILE* file = fopen(path, "wb");
    if (!file) return false;
    fwrite(pem.data(), 1, pem.size(), file);
    fclose(file);
    return true;
}

static bool server_handshake(SOCKET socket, PCredHandle credential, CtxtHandle* context,
                             std::vector<char>& pending) {
    bool first = true;
    for (int round = 0; round < 12; ++round) {
        if (pending.empty()) {
            if (recv_some(socket, pending) <= 0) return false;
        }
        SecBuffer input[2]{};
        input[0].BufferType = SECBUFFER_TOKEN;
        input[0].pvBuffer = pending.data();
        input[0].cbBuffer = static_cast<DWORD>(pending.size());
        input[1].BufferType = SECBUFFER_EMPTY;
        SecBufferDesc input_desc{SECBUFFER_VERSION, 2, input};

        SecBuffer output[1]{};
        output[0].BufferType = SECBUFFER_TOKEN;
        SecBufferDesc output_desc{SECBUFFER_VERSION, 1, output};

        DWORD flags = ASC_REQ_STREAM | ASC_REQ_ALLOCATE_MEMORY | ASC_REQ_CONFIDENTIALITY |
                      ASC_REQ_SEQUENCE_DETECT | ASC_REQ_REPLAY_DETECT | ASC_REQ_EXTENDED_ERROR;
        DWORD out_flags = 0;
        SECURITY_STATUS status = AcceptSecurityContext(
            credential, first ? NULL : context, &input_desc, flags, 0, context, &output_desc,
            &out_flags, NULL);
        first = false;

        if (output[0].pvBuffer && output[0].cbBuffer) {
            send_all(socket, static_cast<char*>(output[0].pvBuffer), output[0].cbBuffer);
            FreeContextBuffer(output[0].pvBuffer);
        }
        DWORD extra = 0;
        for (auto& buffer : input) {
            if (buffer.BufferType == SECBUFFER_EXTRA) extra = buffer.cbBuffer;
        }
        if (status == SEC_E_OK) {
            pending.erase(pending.begin(), pending.end() - extra);
            return true;
        }
        if (status == SEC_E_INCOMPLETE_MESSAGE) continue;
        if (status == SEC_I_CONTINUE_NEEDED) {
            pending.erase(pending.begin(), pending.end() - extra);
            continue;
        }
        return false;
    }
    return false;
}

// 1 = plaintext produced, 0 = needs more bytes, -1 = closed, -2 = refused.
static int tls_read(CtxtHandle* context, std::vector<char>& pending, std::vector<char>& plain) {
    if (pending.size() < 5) return 0;
    SecBuffer input[4]{};
    input[0].BufferType = SECBUFFER_DATA;
    input[0].pvBuffer = pending.data();
    input[0].cbBuffer = static_cast<DWORD>(pending.size());
    for (int i = 1; i < 4; ++i) input[i].BufferType = SECBUFFER_EMPTY;
    SecBufferDesc desc{SECBUFFER_VERSION, 4, input};
    SECURITY_STATUS status = DecryptMessage(context, &desc, 0, NULL);
    if (status == SEC_E_INCOMPLETE_MESSAGE) return 0;
    if (status == SEC_I_CONTEXT_EXPIRED) return -1;
    if (status != SEC_E_OK && status != SEC_I_RENEGOTIATE) {
        printf("tls_read refused status %08lx bytes %zu type0 %lu\n",
               static_cast<unsigned long>(status), pending.size(),
               static_cast<unsigned long>(input[0].BufferType));
        return -2;
    }
    DWORD extra = 0;
    for (auto& buffer : input) {
        if (buffer.BufferType == SECBUFFER_DATA) {
            const char* begin = static_cast<const char*>(buffer.pvBuffer);
            plain.insert(plain.end(), begin, begin + buffer.cbBuffer);
        }
        if (buffer.BufferType == SECBUFFER_EXTRA) extra = buffer.cbBuffer;
    }
    pending.erase(pending.begin(), pending.end() - extra);
    return 1;
}

static bool tls_write(SOCKET socket, CtxtHandle* context, const char* data, size_t length,
                      const SecPkgContext_StreamSizes& sizes) {
    while (length > 0) {
        DWORD chunk = static_cast<DWORD>(
            length < sizes.cbMaximumMessage ? length : sizes.cbMaximumMessage);
        std::vector<char> record(sizes.cbHeader + chunk + sizes.cbTrailer);
        memcpy(record.data() + sizes.cbHeader, data, chunk);
        SecBuffer buffers[4]{};
        buffers[0].BufferType = SECBUFFER_STREAM_HEADER;
        buffers[0].pvBuffer = record.data();
        buffers[0].cbBuffer = sizes.cbHeader;
        buffers[1].BufferType = SECBUFFER_DATA;
        buffers[1].pvBuffer = record.data() + sizes.cbHeader;
        buffers[1].cbBuffer = chunk;
        buffers[2].BufferType = SECBUFFER_STREAM_TRAILER;
        buffers[2].pvBuffer = record.data() + sizes.cbHeader + chunk;
        buffers[2].cbBuffer = sizes.cbTrailer;
        buffers[3].BufferType = SECBUFFER_EMPTY;
        SecBufferDesc desc{SECBUFFER_VERSION, 4, buffers};
        if (EncryptMessage(context, 0, &desc, 0) != SEC_E_OK) return false;
        DWORD total = buffers[0].cbBuffer + buffers[1].cbBuffer + buffers[2].cbBuffer;
        if (!send_all(socket, record.data(), static_cast<int>(total))) return false;
        data += chunk;
        length -= chunk;
    }
    return true;
}

static void serve_once(SOCKET listener, PCCERT_CONTEXT certificate) {
    SOCKET connection = accept(listener, NULL, NULL);
    printf("server accept %lld\n", (long long)connection);
    if (connection == INVALID_SOCKET) return;
    CredHandle credential{};
    SCHANNEL_CRED settings{};
    settings.dwVersion = SCHANNEL_CRED_VERSION;
    settings.cCreds = 1;
    settings.paCred = &certificate;
    settings.grbitEnabledProtocols = SP_PROT_TLS1_2_SERVER;
    settings.dwFlags = SCH_USE_STRONG_CRYPTO;
    TimeStamp expiry{};
    if (AcquireCredentialsHandle(NULL, UNISP_NAME, SECPKG_CRED_INBOUND, NULL, &settings, NULL, NULL,
                                 &credential, &expiry) != SEC_E_OK) {
        printf("REFUSED credential-inbound\n");
        closesocket(connection);
        return;
    }
    CtxtHandle context{};
    std::vector<char> pending;
    if (!server_handshake(connection, &credential, &context, pending)) {
        printf("REFUSED server-handshake %lu\n", GetLastError());
        closesocket(connection);
        return;
    }
    printf("server handshake ok\n");
    SecPkgContext_StreamSizes sizes{};
    if (QueryContextAttributes(&context, SECPKG_ATTR_STREAM_SIZES, &sizes) != SEC_E_OK) {
        printf("REFUSED stream-sizes\n");
        closesocket(connection);
        return;
    }
    std::vector<char> plain;
    bool headers = false;
    for (int round = 0; round < 40 && !headers; ++round) {
        int read = tls_read(&context, pending, plain);
        if (read < 0) break;
        if (read == 0) {
            if (recv_some(connection, pending) <= 0) break;
            continue;
        }
        std::string text(plain.begin(), plain.end());
        headers = text.find("\r\n\r\n") != std::string::npos;
    }
    printf("server headers %d plain %zu\n", headers ? 1 : 0, plain.size());
    const char* body = "{\"held\":true,\"transport\":\"schannel-tls12\",\"cipher\":\"negotiated\"}";
    char response[512];
    int length = snprintf(response, sizeof(response),
                          "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %zu\r\n"
                          "Connection: close\r\n\r\n%s",
                          strlen(body), body);
    printf("server write %d\n", tls_write(connection, &context, response, length, sizes) ? 1 : 0);
    DeleteSecurityContext(&context);
    FreeCredentialsHandle(&credential);
    closesocket(connection);
}

static bool client_handshake(SOCKET socket, CredHandle* credential, CtxtHandle* context,
                             std::vector<char>& pending) {
    bool first = true;
    for (int round = 0; round < 12; ++round) {
        SecBuffer input[2]{};
        input[0].BufferType = SECBUFFER_TOKEN;
        input[0].pvBuffer = pending.empty() ? NULL : pending.data();
        input[0].cbBuffer = static_cast<DWORD>(pending.size());
        input[1].BufferType = SECBUFFER_EMPTY;
        SecBufferDesc input_desc{SECBUFFER_VERSION, 2, input};

        SecBuffer output{SECBUFFER_TOKEN, NULL, 0};
        SecBufferDesc output_desc{SECBUFFER_VERSION, 1, &output};

        DWORD flags = ISC_REQ_STREAM | ISC_REQ_MANUAL_CRED_VALIDATION | ISC_REQ_CONFIDENTIALITY |
                      ISC_REQ_SEQUENCE_DETECT | ISC_REQ_REPLAY_DETECT | ISC_REQ_ALLOCATE_MEMORY;
        DWORD out_flags = 0;
        SECURITY_STATUS status = InitializeSecurityContextA(
            credential, first ? NULL : context, const_cast<char*>("127.0.0.1"), flags, 0, 0,
            first ? NULL : &input_desc, 0, context, &output_desc, &out_flags, NULL);
        first = false;
        if (output.pvBuffer && output.cbBuffer) {
            send_all(socket, static_cast<char*>(output.pvBuffer), output.cbBuffer);
            FreeContextBuffer(output.pvBuffer);
        }
        printf("client round %d status %08lx out %lu pending %zu\n", round,
               static_cast<unsigned long>(status),
               static_cast<unsigned long>(output.cbBuffer), pending.size());
        if (status == SEC_E_OK) return true;
        if (status == SEC_I_CONTINUE_NEEDED) {
            pending.clear();
            if (recv_some(socket, pending) <= 0) return false;
            continue;
        }
        if (status == SEC_E_INCOMPLETE_MESSAGE) {
            if (recv_some(socket, pending) <= 0) return false;
            continue;
        }
        printf("REFUSED client-handshake %08lx\n", static_cast<unsigned long>(status));
        return false;
    }
    return false;
}

static bool client_run(int port, std::string& response) {
    SOCKET socket = ::socket(AF_INET, SOCK_STREAM, 0);
    if (socket == INVALID_SOCKET) return false;
    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_port = htons(static_cast<unsigned short>(port));
    address.sin_addr.s_addr = inet_addr("127.0.0.1");
    if (connect(socket, reinterpret_cast<sockaddr*>(&address), sizeof(address)) != 0) {
        closesocket(socket);
        return false;
    }
    CredHandle credential{};
    SCHANNEL_CRED settings{};
    settings.dwVersion = SCHANNEL_CRED_VERSION;
    settings.grbitEnabledProtocols = SP_PROT_TLS1_2_CLIENT;
    settings.dwFlags = SCH_USE_STRONG_CRYPTO;
    TimeStamp expiry{};
    SECURITY_STATUS acquired = AcquireCredentialsHandle(NULL, UNISP_NAME, SECPKG_CRED_OUTBOUND, NULL,
                                                        &settings, NULL, NULL, &credential, &expiry);
    if (acquired != SEC_E_OK) {
        printf("REFUSED client-credential %08lx\n", static_cast<unsigned long>(acquired));
        closesocket(socket);
        return false;
    }
    CtxtHandle context{};
    std::vector<char> pending;
    if (!client_handshake(socket, &credential, &context, pending)) {
        FreeCredentialsHandle(&credential);
        closesocket(socket);
        return false;
    }
    printf("client handshake ok\n");
    // A TLS 1.2 server may send a NewSessionTicket after its Finished. InitializeSecurityContext returns OK with
    // that ticket left in the input buffer, and DecryptMessage refuses it as SEC_E_INVALID_TOKEN. The request has
    // not been sent yet, so those bytes cannot be the response. The ticket is a resumption optimisation and is
    // dropped here; a session that needs resumption feeds it back through InitializeSecurityContext.
    pending.clear();
    SecPkgContext_StreamSizes sizes{};
    if (QueryContextAttributes(&context, SECPKG_ATTR_STREAM_SIZES, &sizes) != SEC_E_OK) {
        printf("REFUSED client-stream-sizes\n");
        DeleteSecurityContext(&context);
        FreeCredentialsHandle(&credential);
        closesocket(socket);
        return false;
    }
    const char* request = "GET /health HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n";
    bool wrote = tls_write(socket, &context, request, strlen(request), sizes);
    printf("client write %d\n", wrote ? 1 : 0);
    if (!wrote) {
        DeleteSecurityContext(&context);
        FreeCredentialsHandle(&credential);
        closesocket(socket);
        return false;
    }
    std::vector<char> plain;
    for (int round = 0; round < 40; ++round) {
        int read = tls_read(&context, pending, plain);
        printf("client read %d plain %zu pending %zu\n", read, plain.size(), pending.size());
        if (read < 0) break;
        if (read == 0) {
            if (recv_some(socket, pending) <= 0) break;
            continue;
        }
        std::string text(plain.begin(), plain.end());
        size_t end = text.find("\r\n\r\n");
        if (end != std::string::npos && text.size() > end + 4) break;
    }
    response.assign(plain.begin(), plain.end());
    DeleteSecurityContext(&context);
    FreeCredentialsHandle(&credential);
    closesocket(socket);
    return !response.empty();
}

int main(int argc, char** argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    printf("step start\n");
    int port = argc > 1 ? atoi(argv[1]) : 0;
    WSADATA winsock{};
    if (WSAStartup(MAKEWORD(2, 2), &winsock) != 0) {
        printf("REFUSED winsock\n");
        return 2;
    }
    _mkdir("probes");
    _mkdir("probes\\build");
    const char* pem_path = "probes/build/cert.pem";
    const char* der_path = "probes/build/cert.der";
    PCCERT_CONTEXT certificate = make_certificate(der_path);
    printf("step certificate %p err %lu\n", (void*)certificate, GetLastError());
    if (!certificate) {
        printf("REFUSED certificate %lu\n", GetLastError());
        return 2;
    }
    if (!export_pem(certificate, pem_path)) {
        printf("REFUSED certificate-export\n");
        return 2;
    }
    BYTE hash[64]{};
    DWORD hash_length = sizeof(hash);
    std::string fingerprint = "unavailable";
    if (CertGetCertificateContextProperty(certificate, CERT_SHA256_HASH_PROP_ID, hash, &hash_length)) {
        static const char* digits = "0123456789abcdef";
        fingerprint.clear();
        for (DWORD i = 0; i < hash_length; ++i) {
            fingerprint.push_back(digits[hash[i] >> 4]);
            fingerprint.push_back(digits[hash[i] & 0x0f]);
        }
    }

    SOCKET listener = ::socket(AF_INET, SOCK_STREAM, 0);
    if (listener == INVALID_SOCKET) {
        printf("REFUSED listener\n");
        return 2;
    }
    BOOL reuse = TRUE;
    setsockopt(listener, SOL_SOCKET, SO_REUSEADDR, reinterpret_cast<char*>(&reuse), sizeof(reuse));
    sockaddr_in address{};
    address.sin_family = AF_INET;
    address.sin_port = htons(static_cast<unsigned short>(port));
    address.sin_addr.s_addr = inet_addr("127.0.0.1");
    if (bind(listener, reinterpret_cast<sockaddr*>(&address), sizeof(address)) != 0) {
        printf("REFUSED bind %d\n", WSAGetLastError());
        return 2;
    }
    if (listen(listener, 4) != 0) {
        printf("REFUSED listen\n");
        return 2;
    }
    int length = sizeof(address);
    getsockname(listener, reinterpret_cast<sockaddr*>(&address), &length);
    port = ntohs(address.sin_port);

    std::thread server(serve_once, listener, certificate);
    std::this_thread::sleep_for(std::chrono::milliseconds(150));
    printf("step client %d\n", port);
    std::string response;
    bool held = client_run(port, response);
    printf("step client done %d\n", held ? 1 : 0);
    server.join();

    printf("port %d\n", port);
    printf("cert %s\n", pem_path);
    printf("sha256 %s\n", fingerprint.c_str());
    printf("client %s\n", held ? "held" : "REFUSED");
    if (held) {
        size_t end = response.find("\r\n");
        printf("status %s\n", response.substr(0, end).c_str());
        size_t body = response.find("\r\n\r\n");
        if (body != std::string::npos) printf("body %s\n", response.substr(body + 4).c_str());
    }
    closesocket(listener);
    CertFreeCertificateContext(certificate);
    WSACleanup();
    return held ? 0 : 1;
}
