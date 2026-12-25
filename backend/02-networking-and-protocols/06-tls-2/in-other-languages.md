# TLS 2 in Other Languages

> **[Intermediate]** · A companion to [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2: Certificates in Your Own Backend]], which makes a self-signed certificate for `localhost` with `openssl`, serves HTTPS from Node, and watches a client refuse the certificate until it is told to trust that one certificate. (TLS is Transport Layer Security.) Every language below makes the same four moves — generate a certificate and its private key, hand both files to a TLS server, set a year's HSTS header, and connect once refusing and once trusting — and what changes is **how each language loads the two files, and how it names the refusal**.

## Before you start

You can already:

- Say what a certificate is, what a chain is, and which of the two files must stay secret → [[backend/02-networking-and-protocols/05-tls-1/index|TLS 1: the handshake and certificates]].
- Make the lesson's certificate with one `openssl` command, and say why a self-signed one is refused by a client that has not been told to trust it. Read §1, §2 and your languages.

After this lesson you will be able to:

1. Serve HTTPS with a self-signed certificate in your language, on a port the kernel picks, answering JSON that names the TLS version negotiated.
2. Connect as a trusting client that succeeds, and as an untrusting client that is refused — without ever switching certificate checking off.
3. Say where TLS typically terminates in production, and which headers your app may then trust and from whom.

## Think of it like this

To prove the box is yours, you need a label signed by the teacher. On your own at home, nobody can sign one for you, so you sign it yourself: "This box is mine. Signed, me." Your little brother, who trusts you, accepts it. A stranger will not. That is a self-signed certificate, and the examples below add the stranger as a second client in the same program: the first connection must be refused, the second — told to trust this one certificate — must succeed.

**Where the analogy stops working.** A label is checked by eye. A certificate is checked by mathematics plus a name: the client verifies the signature, then checks that the name it asked for (`localhost`, in the subject alternative name field) is the name the certificate claims. Connect to the same server calling it `127.0.0.1` and the check can fail even though the signature is fine. And in production the label often is not on your box at all: a guard at the school gate — the load balancer — holds it, opens every box, and passes the contents inside by hand. §1 ends with what that does to your app.

## 1. Two files, one trust decision

| Language | Hand the server its key and certificate | Trust this one certificate | Refusal when you do not |
|---|---|---|---|
| TypeScript — Node | `key` and `cert` buffers to `https.createServer`, with `minVersion` | the `ca` option on the client | `DEPTH_ZERO_SELF_SIGNED_CERT` |
| Python | `SSLContext.load_cert_chain(certfile=..., keyfile=...)`, `minimum_version` set | `ssl.create_default_context(cafile=cert_path)` | `SSLCertVerificationError` |
| Go | `tls.Config` with `Certificates` and `MinVersion`, via `tls.Listen` | a `tls.Config` whose `RootCAs` pool holds the certificate | an error naming the unknown certificate authority |
| Java | a `PKCS12` keystore behind `KeyManagerFactory`, into an `SSLContext` server socket | a trust store holding the certificate, via `TrustManagerFactory` | an `SSLHandshakeException` caused by a certificate failure |
| Rust | the `rustls` crate: `ServerConfig::builder().with_single_cert(...)` | a `RootCertStore` given the parsed certificate | a handshake error on the first read or write |
| C# | `X509Certificate2.CreateFromPemFile(certPath, keyPath)` into `SslStream.AuthenticateAsServer` | a validation callback that accepts only that certificate's thumbprint | an `AuthenticationException` |

Three things are the same everywhere, because the lesson and the protocol are the same: the **private key stays secret and the certificate is public**, so the key file is generated into a temporary directory below and is never printed or logged; **the client checks the name `localhost` in the subject alternative name field, not the common name and not the address it dialled**, which is why every client below asks for the name `localhost` while connecting to a loopback address; and **TLS 1.2 is the floor**, because the lesson sets `minVersion: "TLSv1.2"` and refuses the old versions in every language here.

What genuinely changes is the loading story. Python's `ssl` module and Go's `crypto/tls` read PEM files directly — PEM being the text armour (`-----BEGIN CERTIFICATE-----`) around the DER bytes inside — so the files the lesson's `openssl` command writes are the files the code opens. Java's key managers want a keystore instead of loose PEM, so the Java example adds one `openssl pkcs12` step to pack the same two files into a `PKCS12` store, and loads the certificate into a trust store the same careful way. C#'s modern framework reads PEM files directly again with `CreateFromPemFile`, but has no "trust this one file" context to hand a client, so the C# example trusts by thumbprint comparison inside a validation callback — accepting only the exact certificate it generated, never a blanket "accept everything". Rust's standard library has no TLS stack at all, which is why its section is the honest exception in this companion.

One more production point the examples cannot show on loopback, stated here so it is not lost: in the usual deployment TLS ends at a load balancer or reverse proxy in front of your app. The balancer holds the certificate, renews it (Let's Encrypt certificates last 90 days and are renewed automatically under ACME, the Automatic Certificate Management Environment), and forwards plain HTTP on a private network. Your app then cannot see that the original request was HTTPS unless the proxy says so with `X-Forwarded-Proto: https`, and cannot see the real client address except in `X-Forwarded-For`. Trust those headers only from your own proxy — if the app is reachable directly, anyone can forge them — and remember the private hop is not automatically safe: regulated systems encrypt it too, often with mTLS, mutual TLS, where the balancer and the app each present a certificate and prove who they are to each other.

## Terms used in this lesson

1. **Certificate authority (CA)**: This is an organisation your client already trusts to sign certificates. A self-signed certificate has no CA behind it, which is why a default client refuses it.
2. **Private key**: This is the secret half of the key pair. It never leaves the server, never goes in git, and never appears in logs. Whoever holds it can impersonate the certificate's owner.
3. **Self-signed certificate**: This is a certificate signed by its own key instead of a CA. It proves possession of the key and nothing about trust, until a client is told to trust that one certificate.
4. **Subject alternative name**: This is the field in a certificate listing the names it is valid for, such as `DNS:localhost`. Clients check this field, not the older common name field.
5. **TLS termination**: This is the place where TLS is decrypted. Everything after that point sees plain HTTP, unless the next hop is encrypted again.
6. **Reverse proxy**: This is a server in front of your app that receives client connections and forwards them, such as a load balancer or nginx. It is the usual owner of the certificate in production.
7. **HSTS (HTTP Strict Transport Security)**: This is a response header telling browsers to use HTTPS only for this site. The examples send `max-age=31536000`, one year in seconds, with `includeSubDomains`.
8. **Mutual TLS (mTLS)**: This is TLS where the client also presents a certificate, so both sides prove who they are. It is common between your own services, where the receiver must know which service is calling.

## 2. Python

Python's `ssl` module wraps sockets and refuses bad certificates by default: `ssl.create_default_context()` trusts only the system store, and `create_default_context(cafile=...)` trusts a system store plus one more certificate file — the exact counterpart of the lesson's `curl --cacert`. The server side is an `SSLContext` from `PROTOCOL_TLS_SERVER` with `minimum_version` set to TLS 1.2, loaded with `load_cert_chain`. One behaviour to notice: the server handshake happens inside `wrap_socket`, so a refusing client raises there in the server thread; the example catches it per connection and keeps listening, because one refused stranger must not stop the server. The certificate is generated with the lesson's own `openssl` command into a temporary directory, so the program is self-contained and the private key never sits in your project.

Save as `main.py`, run with `python3 main.py` (the `openssl` command from the main lesson must be on your path):

```python
import socket
import ssl
import subprocess
import tempfile
import threading


def make_certificate(directory: str) -> tuple[str, str]:
    key_path = f"{directory}/key.pem"
    cert_path = f"{directory}/cert.pem"
    subprocess.run(
        [
            "openssl", "req", "-x509", "-newkey", "ec",
            "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes",
            "-keyout", key_path, "-out", cert_path, "-days", "30",
            "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost",
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return key_path, cert_path


def serve_one(conn: ssl.SSLSocket) -> None:
    with conn:
        request = b""
        while b"\r\n\r\n" not in request:
            chunk = conn.recv(1024)
            if not chunk:
                return
            request += chunk
        body = f'{{"menu":["jollof","suya"],"tls":"{conn.version()}"}}'
        head = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: application/json\r\n"
            "Strict-Transport-Security: max-age=31536000; includeSubDomains\r\n"
            f"Content-Length: {len(body.encode('utf-8'))}\r\n"
            "Connection: close\r\n\r\n"
        )
        conn.sendall((head + body).encode("utf-8"))


def serve(listener: socket.socket, context: ssl.SSLContext, stop: threading.Event) -> None:
    listener.settimeout(0.2)
    while not stop.is_set():
        try:
            conn, _addr = listener.accept()
        except TimeoutError:
            continue
        try:
            tls_conn = context.wrap_socket(conn, server_side=True)
        except (ssl.SSLError, OSError):
            conn.close()
            continue  # a client that refused the certificate ends there
        threading.Thread(target=serve_one, args=(tls_conn,), daemon=True).start()


def get(port: int, context: ssl.SSLContext) -> str:
    with socket.create_connection(("127.0.0.1", port), timeout=5) as raw:
        with context.wrap_socket(raw, server_hostname="localhost") as conn:
            conn.sendall(b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
            data = b""
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                data += chunk
    return data.decode("utf-8")


def main() -> None:
    with tempfile.TemporaryDirectory() as directory:
        key_path, cert_path = make_certificate(directory)
        server_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        server_context.minimum_version = ssl.TLSVersion.TLSv1_2
        server_context.load_cert_chain(certfile=cert_path, keyfile=key_path)

        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("127.0.0.1", 0))  # port 0: the kernel picks a free port
        listener.listen(5)
        port = listener.getsockname()[1]

        stop = threading.Event()
        server = threading.Thread(target=serve, args=(listener, server_context, stop), daemon=True)
        server.start()

        try:
            refusing = ssl.create_default_context()  # trusts only the system store
            try:
                get(port, refusing)
                raise AssertionError("untrusting client was not refused")
            except ssl.SSLCertVerificationError:
                pass  # the client did its job: this certificate is self-signed

            trusting = ssl.create_default_context(cafile=cert_path)
            response = get(port, trusting)
        finally:
            stop.set()
            server.join(timeout=2)
            listener.close()

    head, body = response.split("\r\n\r\n", 1)
    hsts = next(line.split(": ", 1)[1] for line in head.split("\r\n") if line.lower().startswith("strict-transport-security:"))
    print(body)
    print(f"hsts: {hsts}")
    print("ok: trusting client verified the self-signed certificate; untrusting client refused it")


if __name__ == "__main__":
    main()
```

```text
{"menu":["jollof","suya"],"tls":"TLSv1.3"}
hsts: max-age=31536000; includeSubDomains
ok: trusting client verified the self-signed certificate; untrusting client refused it
```

**Verified here:** `python3 main.py` — checked with Python 3.14.10. The untrusting client raises `ssl.SSLCertVerificationError`; never "fix" that with an unverified context, which is checking nothing under a friendlier name.

## 3. Go

Go's `crypto/tls` is the same shape with error values instead of exceptions. `tls.LoadX509KeyPair` reads the lesson's two PEM files, `tls.Listen` is `net.Listen` with a `tls.Config` attached, and `MinVersion` refuses TLS 1.0 and 1.1 exactly as the lesson's `minVersion` does. The trusting client builds the trust decision explicitly: a fresh `x509.CertPool` with `AppendCertsFromPEM` adding just this certificate, in a `tls.Config` that also sets `ServerName: "localhost"` so the name check runs against the certificate's subject alternative name. A refused handshake surfaces lazily — `tls.Dial` returns the certificate error here, because Dial completes the handshake, while on the server side a refused client can fail its first read; either way it ends one goroutine, never the listener. `ConnectionState().Version` is Go's `getProtocol`, mapped by hand to the lesson's `"TLSv1.3"` spelling.

Save as `main.go`, run with `go run main.go` (the `openssl` command from the main lesson must be on your path):

```go
package main

import (
	"crypto/tls"
	"crypto/x509"
	"fmt"
	"io"
	"log"
	"net"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

func makeCertificate(dir string) (string, string) {
	keyPath := filepath.Join(dir, "key.pem")
	certPath := filepath.Join(dir, "cert.pem")
	cmd := exec.Command("openssl", "req", "-x509", "-newkey", "ec",
		"-pkeyopt", "ec_paramgen_curve:P-256", "-nodes",
		"-keyout", keyPath, "-out", certPath, "-days", "30",
		"-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost")
	cmd.Stdout = io.Discard
	cmd.Stderr = io.Discard
	if err := cmd.Run(); err != nil {
		log.Fatalf("openssl: %v", err)
	}
	return keyPath, certPath
}

func serveOne(conn *tls.Conn) {
	defer conn.Close()
	buf := make([]byte, 4096)
	request := []byte{}
	for !strings.Contains(string(request), "\r\n\r\n") {
		n, err := conn.Read(buf)
		if n > 0 {
			request = append(request, buf[:n]...)
		}
		if err != nil {
			return
		}
	}
	version := "TLSv1.2"
	if conn.ConnectionState().Version == tls.VersionTLS13 {
		version = "TLSv1.3"
	}
	body := fmt.Sprintf(`{"menu":["jollof","suya"],"tls":"%s"}`, version)
	head := "HTTP/1.1 200 OK\r\n" +
		"Content-Type: application/json\r\n" +
		"Strict-Transport-Security: max-age=31536000; includeSubDomains\r\n" +
		fmt.Sprintf("Content-Length: %d\r\n", len(body)) +
		"Connection: close\r\n\r\n"
	io.WriteString(conn, head+body)
}

func serve(listener net.Listener) {
	for {
		conn, err := listener.Accept()
		if err != nil {
			return // the listener was closed: this program is done
		}
		go serveOne(conn.(*tls.Conn)) // a refused handshake ends this goroutine only
	}
}

func get(addr string, config *tls.Config) (string, error) {
	conn, err := tls.Dial("tcp", addr, config)
	if err != nil {
		return "", err
	}
	defer conn.Close()
	if _, err := io.WriteString(conn, "GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n"); err != nil {
		return "", err
	}
	data, err := io.ReadAll(conn)
	return string(data), err
}

func main() {
	dir, err := os.MkdirTemp("", "tls2-go-")
	if err != nil {
		log.Fatal(err)
	}
	defer os.RemoveAll(dir)
	keyPath, certPath := makeCertificate(dir)
	certPEM, err := os.ReadFile(certPath)
	if err != nil {
		log.Fatal(err)
	}
	keyPair, err := tls.LoadX509KeyPair(certPath, keyPath)
	if err != nil {
		log.Fatal(err)
	}
	serverConfig := &tls.Config{
		Certificates: []tls.Certificate{keyPair},
		MinVersion:   tls.VersionTLS12, // refuse the old, broken versions
	}
	listener, err := tls.Listen("tcp", "127.0.0.1:0", serverConfig) // port 0: kernel picks a port
	if err != nil {
		log.Fatal(err)
	}
	defer listener.Close()
	go serve(listener)

	refusing := &tls.Config{ServerName: "localhost", MinVersion: tls.VersionTLS12}
	if _, err := get(listener.Addr().String(), refusing); err == nil {
		log.Fatal("untrusting client was not refused")
	} else if !strings.Contains(err.Error(), "certificate signed by unknown authority") &&
		!strings.Contains(err.Error(), "self-signed") && !strings.Contains(err.Error(), "certificate") {
		log.Fatalf("untrusting client failed for the wrong reason: %v", err)
	}

	roots := x509.NewCertPool()
	if !roots.AppendCertsFromPEM(certPEM) {
		log.Fatal("could not add the certificate to the trust pool")
	}
	trusting := &tls.Config{RootCAs: roots, ServerName: "localhost", MinVersion: tls.VersionTLS12}
	response, err := get(listener.Addr().String(), trusting)
	if err != nil {
		log.Fatal(err)
	}
	head, body, _ := strings.Cut(response, "\r\n\r\n")
	hsts := ""
	for _, line := range strings.Split(head, "\r\n") {
		if strings.HasPrefix(strings.ToLower(line), "strict-transport-security:") {
			hsts = strings.TrimSpace(line[len("Strict-Transport-Security:"):])
		}
	}
	fmt.Println(body)
	fmt.Printf("hsts: %s\n", hsts)
	fmt.Println("ok: trusting client verified the self-signed certificate; untrusting client refused it")
}
```

```text
{"menu":["jollof","suya"],"tls":"TLSv1.3"}
hsts: max-age=31536000; includeSubDomains
ok: trusting client verified the self-signed certificate; untrusting client refused it
```

**Verified here:** `go run main.go` — checked with Go 1.26. The refusal error names the unknown authority; inspect it with `errors.As` into an `x509.UnknownAuthorityError` if you ever need the case distinguished from an expired certificate.

## 4. Java

Java splits the job the way it splits most of the JDK: a `KeyManagerFactory` supplies your identity (certificate plus private key, from a keystore), a `TrustManagerFactory` supplies who you trust, and an `SSLContext` combines them into socket factories. The lesson's loose PEM files therefore take one extra step below: the example packs key and certificate into a `PKCS12` keystore with `openssl pkcs12`, because that is the keystore format the JDK key managers read natively. Two client details carry the lesson's name check: `SNIHostName("localhost")` sends the name in the handshake, and `setEndpointIdentificationAlgorithm("HTTPS")` turns on checking that name against the certificate — a raw `SSLSocket` does not verify the name unless you ask it to, unlike the higher-level `HttpClient`. `setEnabledProtocols` is the `minVersion` floor, and `getSession().getProtocol()` is the negotiated version the lesson prints.

Save as `Tls2.java`, run with `javac Tls2.java && java Tls2` (the `openssl` command from the main lesson must be on your path):

```java
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.KeyStore;
import java.security.cert.Certificate;
import java.security.cert.CertificateFactory;
import java.util.Arrays;
import javax.net.ssl.KeyManagerFactory;
import javax.net.ssl.SSLContext;
import javax.net.ssl.SSLServerSocket;
import javax.net.ssl.SSLServerSocketFactory;
import javax.net.ssl.SSLSocket;
import javax.net.ssl.SSLSocketFactory;
import javax.net.ssl.TrustManagerFactory;

public final class Tls2 {
    static void makeCertificate(Path dir) throws Exception {
        Path key = dir.resolve("key.pem");
        Path cert = dir.resolve("cert.pem");
        Path store = dir.resolve("tls.p12");
        ProcessBuilder make = new ProcessBuilder("openssl", "req", "-x509", "-newkey", "ec",
                "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes",
                "-keyout", key.toString(), "-out", cert.toString(), "-days", "30",
                "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost");
        make.redirectErrorStream(true);
        if (make.start().waitFor() != 0) throw new AssertionError("openssl req failed");
        ProcessBuilder pack = new ProcessBuilder("openssl", "pkcs12", "-export",
                "-inkey", key.toString(), "-in", cert.toString(),
                "-out", store.toString(), "-passout", "pass:changeit", "-name", "localhost");
        pack.redirectErrorStream(true);
        if (pack.start().waitFor() != 0) throw new AssertionError("openssl pkcs12 failed");
    }

    static SSLContext serverContext(Path dir) throws Exception {
        char[] password = "changeit".toCharArray();
        KeyStore keys = KeyStore.getInstance("PKCS12");
        try (InputStream in = Files.newInputStream(dir.resolve("tls.p12"))) {
            keys.load(in, password);
        }
        KeyManagerFactory managers = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());
        managers.init(keys, password);
        SSLContext context = SSLContext.getInstance("TLS");
        context.init(managers.getKeyManagers(), null, null);
        return context;
    }

    static SSLContext clientContext(Path certFile, boolean trustIt) throws Exception {
        SSLContext context = SSLContext.getInstance("TLS");
        if (!trustIt) {
            context.init(null, null, null); // the default trust store: this certificate is not in it
            return context;
        }
        KeyStore trust = KeyStore.getInstance(KeyStore.getDefaultType());
        trust.load(null, null);
        CertificateFactory factory = CertificateFactory.getInstance("X.509");
        Certificate cert;
        try (InputStream in = Files.newInputStream(certFile)) {
            cert = factory.generateCertificate(in);
        }
        trust.setCertificateEntry("localhost", cert); // trust this one certificate, like curl --cacert
        TrustManagerFactory managers = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
        managers.init(trust);
        context.init(null, managers.getTrustManagers(), null);
        return context;
    }

    static String get(int port, SSLContext context) throws Exception {
        SSLSocketFactory factory = context.getSocketFactory();
        try (SSLSocket socket = (SSLSocket) factory.createSocket(InetAddress.getLoopbackAddress(), port)) {
            javax.net.ssl.SSLParameters params = socket.getSSLParameters();
            params.setServerNames(java.util.List.of(new javax.net.ssl.SNIHostName("localhost")));
            params.setEndpointIdentificationAlgorithm("HTTPS"); // check the name in the certificate
            socket.setSSLParameters(params);
            // The handshake happens on startHandshake; naming localhost is what makes
            // the certificate's subjectAltName checkable instead of checking 127.0.0.1.
            socket.startHandshake();
            socket.getOutputStream().write(
                    "GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n".getBytes(StandardCharsets.UTF_8));
            socket.getOutputStream().flush();
            ByteArrayOutputStream data = new ByteArrayOutputStream();
            socket.getInputStream().transferTo(data);
            return data.toString(StandardCharsets.UTF_8);
        }
    }

    static void serveOne(SSLSocket socket) {
        try (socket) {
            socket.startHandshake();
            ByteArrayOutputStream request = new ByteArrayOutputStream();
            byte[] buf = new byte[1024];
            while (!request.toString(StandardCharsets.UTF_8).contains("\r\n\r\n")) {
                int n = socket.getInputStream().read(buf);
                if (n < 0) return;
                request.write(buf, 0, n);
            }
            String body = "{\"menu\":[\"jollof\",\"suya\"],\"tls\":\"" + socket.getSession().getProtocol() + "\"}";
            String head = "HTTP/1.1 200 OK\r\n"
                    + "Content-Type: application/json\r\n"
                    + "Strict-Transport-Security: max-age=31536000; includeSubDomains\r\n"
                    + "Content-Length: " + body.getBytes(StandardCharsets.UTF_8).length + "\r\n"
                    + "Connection: close\r\n\r\n";
            socket.getOutputStream().write((head + body).getBytes(StandardCharsets.UTF_8));
            socket.getOutputStream().flush();
        } catch (Exception ignored) {
            // A refused handshake ends this connection only, never the listener.
        }
    }

    public static void main(String[] args) throws Exception {
        Path dir = Files.createTempDirectory("tls2-java-");
        makeCertificate(dir);
        SSLServerSocketFactory factory = serverContext(dir).getServerSocketFactory();
        SSLServerSocket listener = (SSLServerSocket) factory.createServerSocket();
        listener.bind(new java.net.InetSocketAddress(InetAddress.getLoopbackAddress(), 0), 5); // port 0: kernel picks
        try (listener) {
            int port = listener.getLocalPort();
            Thread server = new Thread(() -> {
                while (!listener.isClosed()) {
                    try {
                        SSLSocket conn = (SSLSocket) listener.accept();
                        new Thread(() -> serveOne(conn)).start();
                    } catch (Exception e) {
                        return; // the listener was closed: this program is done
                    }
                }
            });
            server.start();

            boolean refused = false;
            try {
                get(port, clientContext(dir.resolve("cert.pem"), false));
            } catch (Exception e) {
                for (Throwable t = e; t != null && !refused; t = t.getCause()) {
                    String s = t.toString();
                    refused = s.contains("Cert") || s.contains("cert") || s.contains("PKIX");
                }
            }
            if (!refused) throw new AssertionError("untrusting client was not refused");

            String response = get(port, clientContext(dir.resolve("cert.pem"), true));
            String head = response.substring(0, response.indexOf("\r\n\r\n"));
            String body = response.substring(response.indexOf("\r\n\r\n") + 4);
            String hsts = Arrays.stream(head.split("\r\n"))
                    .filter(line -> line.toLowerCase().startsWith("strict-transport-security:"))
                    .findFirst().orElseThrow()
                    .substring("Strict-Transport-Security:".length()).trim();
            System.out.println(body);
            System.out.println("hsts: " + hsts);
            System.out.println("ok: trusting client verified the self-signed certificate; untrusting client refused it");
        }
    }
}
```

```text
{"menu":["jollof","suya"],"tls":"TLSv1.3"}
hsts: max-age=31536000; includeSubDomains
ok: trusting client verified the self-signed certificate; untrusting client refused it
```

**Verified here:** `javac Tls2.java && java Tls2` — checked with Java 21.0.13. The refusal arrives as an `SSLHandshakeException` whose cause chain names the certificate path failure, which is why the example walks the causes instead of pattern-matching one message.

## 5. Rust

Rust is the exception that proves the §1 table: the standard library owns `TcpListener` and `TcpStream` and nothing above them — there is no TLS stack in `std`, and hand-writing a TLS handshake in a teaching example would be cryptography coursework, not this lesson. Production Rust does TLS with the `rustls` crate (or an OpenSSL-backed crate), and the shape below is that shape: parse the lesson's PEM files with `rustls_pki_types`, build a `ServerConfig` with `with_single_cert`, wrap each accepted `TcpStream` in a `StreamOwned` so the connection speaks `Read` and `Write` exactly like the plain socket in [[backend/02-networking-and-protocols/01-tcp-ip-1/in-other-languages|TCP/IP 1 in Other Languages]], and build the client with a `RootCertStore` holding just this certificate — or an empty one, for the refusal. `protocol_version()` on the server connection is the version the lesson prints; rustls speaks TLS 1.2 and 1.3 only, so the `minVersion` floor needs no setting. The certificate files are the lesson's: generate them with the `openssl` command from Step 1 first, in the directory you run from.

Save as `main.rs` in a small Cargo project with the `rustls` dependency (default features), then run with `cargo run`:

```rust
use rustls::pki_types::pem::PemObject;
use rustls::pki_types::{CertificateDer, PrivateKeyDer, ServerName};
use rustls::{ClientConfig, ClientConnection, ProtocolVersion, RootCertStore, ServerConfig, ServerConnection, StreamOwned};
use std::fs;
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::Arc;
use std::thread;

fn serve_one(stream: TcpStream, config: Arc<ServerConfig>) {
    let Ok(conn) = ServerConnection::new(config) else { return };
    let mut tls = StreamOwned::new(conn, stream);
    let mut request = Vec::new();
    let mut buf = [0u8; 1024];
    loop {
        match tls.read(&mut buf) {
            Ok(0) | Err(_) => return,
            Ok(n) => {
                request.extend_from_slice(&buf[..n]);
                if request.windows(4).any(|w| w == b"\r\n\r\n") {
                    break;
                }
            }
        }
    }
    let version = match tls.conn.protocol_version() {
        Some(ProtocolVersion::TLSv1_3) => "TLSv1.3",
        _ => "TLSv1.2",
    };
    let body = format!("{{\"menu\":[\"jollof\",\"suya\"],\"tls\":\"{version}\"}}");
    let head = format!(
        "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nStrict-Transport-Security: max-age=31536000; includeSubDomains\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
        body.len()
    );
    let _ = tls.write_all((head + &body).as_bytes());
}

fn get(stream: TcpStream, config: Arc<ClientConfig>) -> std::io::Result<String> {
    let name = ServerName::try_from("localhost").expect("localhost is a valid name");
    let conn = ClientConnection::new(config, name).expect("client connection");
    let mut tls = StreamOwned::new(conn, stream);
    tls.write_all(b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")?;
    let mut data = Vec::new();
    tls.read_to_end(&mut data)?;
    Ok(String::from_utf8_lossy(&data).into_owned())
}

fn main() {
    let cert_pem = fs::read("cert.pem").expect("cert.pem from the openssl step");
    let key_pem = fs::read("key.pem").expect("key.pem from the openssl step");
    let certs: Vec<CertificateDer<'static>> = CertificateDer::pem_slice_iter(&cert_pem)
        .map(|cert| cert.expect("parse certificate").into_owned())
        .collect();
    let key: PrivateKeyDer<'static> =
        PrivateKeyDer::from_pem_slice(&key_pem).expect("parse private key");
    let server_config = Arc::new(
        ServerConfig::builder()
            .with_no_client_auth()
            .with_single_cert(certs.clone(), key)
            .expect("server config"),
    );

    let listener = TcpListener::bind("127.0.0.1:0").expect("bind"); // port 0: kernel picks a port
    let addr = listener.local_addr().expect("local addr");
    let serving = Arc::clone(&server_config);
    let server = thread::spawn(move || {
        for stream in listener.incoming() {
            let Ok(stream) = stream else { break };
            let config = Arc::clone(&serving);
            thread::spawn(move || serve_one(stream, config));
        }
    });

    // A client with an empty trust store must refuse this self-signed certificate.
    let refusing = Arc::new(
        ClientConfig::builder()
            .with_root_certificates(RootCertStore::empty())
            .with_no_client_auth(),
    );
    let refused = get(TcpStream::connect(addr).expect("connect"), refusing).is_err();
    assert!(refused, "untrusting client was not refused");

    let mut roots = RootCertStore::empty();
    roots.add_parsable_certificates(certs);
    let trusting = Arc::new(
        ClientConfig::builder()
            .with_root_certificates(roots)
            .with_no_client_auth(),
    );
    let response = get(TcpStream::connect(addr).expect("connect"), trusting).expect("trusting get");
    let _ = server; // the listener thread ends when the process does

    let (head, body) = response.split_once("\r\n\r\n").expect("head and body");
    let hsts = head
        .lines()
        .find(|line| line.to_lowercase().starts_with("strict-transport-security:"))
        .expect("hsts header")
        .splitn(2, ": ")
        .nth(1)
        .expect("hsts value");
    println!("{body}");
    println!("hsts: {hsts}");
    println!("ok: trusting client verified the self-signed certificate; untrusting client refused it");
}
```

```text
{"menu":["jollof","suya"],"tls":"TLSv1.3"}
hsts: max-age=31536000; includeSubDomains
ok: trusting client verified the self-signed certificate; untrusting client refused it
```

**Not run here:** the standard library has no TLS stack, and no crate was fetched while this companion was checked, so this example is shown unrun and the block above is its expected output, not a captured one. Its Python, Go and Java twins above produce exactly those three lines; the API names used (`with_single_cert`, `pem_slice_iter`, `StreamOwned`, `RootCertStore`) are rustls 0.23 names, checked against the crate sources present on this machine.

## 6. C#

C# does TLS over its socket types with `SslStream` from `System.Net.Security`: wrap the `NetworkStream`, then `AuthenticateAsServer` or `AuthenticateAsClient` with an options object naming the certificate, the protocols allowed (the lesson's floor, here `Tls12 | Tls13`), and the target host whose name must match the certificate. `X509Certificate2.CreateFromPemFile` reads the lesson's two PEM files in one call, which is the closest any language here gets to the lesson's two-file shape. The trusting client has no "add this one file" setting, so the example uses the validation callback the way it should be used in tests: accept only a certificate whose thumbprint equals the generated certificate's thumbprint — a precise trust decision, not the blanket `return true` that switches checking off, which the main lesson warns against by name. With no callback at all, the default validation refuses the self-signed certificate with an `AuthenticationException`. In a real project ASP.NET Core's Kestrel server owns all of this behind `UseHttps`, exactly as at a load balancer.

Save as `Program.cs` (any modern .NET project: `dotnet new console`, replace its `Program.cs`, then `dotnet run`; the `openssl` command from the main lesson must be on your path):

```csharp
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Net.Security;
using System.Net.Sockets;
using System.Security.Authentication;
using System.Security.Cryptography.X509Certificates;
using System.Text;
using System.Threading;

static class Program
{
    static (string KeyPath, string CertPath) MakeCertificate(string dir)
    {
        string keyPath = Path.Combine(dir, "key.pem");
        string certPath = Path.Combine(dir, "cert.pem");
        var start = new ProcessStartInfo("openssl", "req -x509 -newkey ec " +
            "-pkeyopt ec_paramgen_curve:P-256 -nodes " +
            $"-keyout {keyPath} -out {certPath} -days 30 " +
            "-subj /CN=localhost -addext subjectAltName=DNS:localhost")
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
        };
        using Process process = Process.Start(start)!;
        process.StandardOutput.ReadToEnd();
        process.StandardError.ReadToEnd();
        process.WaitForExit();
        if (process.ExitCode != 0) throw new Exception("openssl req failed");
        return (keyPath, certPath);
    }

    static string ProtocolName(SslProtocols protocol) =>
        protocol == SslProtocols.Tls13 ? "TLSv1.3" : "TLSv1.2";

    static void ServeOne(TcpClient conn, X509Certificate2 cert)
    {
        using (conn)
        using (var ssl = new SslStream(conn.GetStream(), false))
        {
            try
            {
                ssl.AuthenticateAsServer(new SslServerAuthenticationOptions
                {
                    ServerCertificate = cert,
                    ClientCertificateRequired = false,
                    EnabledSslProtocols = SslProtocols.Tls12 | SslProtocols.Tls13,
                });
                var request = new List<byte>();
                byte[] buf = new byte[1024];
                while (Encoding.UTF8.GetString(request.ToArray()).IndexOf("\r\n\r\n", StringComparison.Ordinal) < 0)
                {
                    int n = ssl.Read(buf, 0, buf.Length);
                    if (n <= 0) return;
                    request.AddRange(new ArraySegment<byte>(buf, 0, n));
                }
                string body = "{\"menu\":[\"jollof\",\"suya\"],\"tls\":\"" + ProtocolName(ssl.SslProtocol) + "\"}";
                string head = "HTTP/1.1 200 OK\r\n"
                    + "Content-Type: application/json\r\n"
                    + "Strict-Transport-Security: max-age=31536000; includeSubDomains\r\n"
                    + $"Content-Length: {Encoding.UTF8.GetByteCount(body)}\r\n"
                    + "Connection: close\r\n\r\n";
                byte[] bytes = Encoding.UTF8.GetBytes(head + body);
                ssl.Write(bytes, 0, bytes.Length);
                ssl.Flush();
            }
            catch (Exception)
            {
                // A refused handshake ends this connection only, never the listener.
            }
        }
    }

    static string Get(int port, X509Certificate2? expected)
    {
        using var client = new TcpClient();
        client.Connect(IPAddress.Loopback, port);
        // With an expected certificate, trust only that one (its thumbprint);
        // with none, the default validation must refuse a self-signed certificate.
        var ssl = expected == null
            ? new SslStream(client.GetStream(), false)
            : new SslStream(client.GetStream(), false,
                (sender, cert, chain, errors) => cert != null && cert.Thumbprint == expected.Thumbprint);
        using (ssl)
        {
            ssl.AuthenticateAsClient(new SslClientAuthenticationOptions
            {
                TargetHost = "localhost",
                EnabledSslProtocols = SslProtocols.Tls12 | SslProtocols.Tls13,
            });
            byte[] request = Encoding.UTF8.GetBytes(
                "GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n");
            ssl.Write(request, 0, request.Length);
            ssl.Flush();
            using var data = new MemoryStream();
            byte[] buf = new byte[4096];
            int n;
            while ((n = ssl.Read(buf, 0, buf.Length)) > 0) data.Write(buf, 0, n);
            return Encoding.UTF8.GetString(data.ToArray());
        }
    }

    static void Main()
    {
        string dir = Path.Combine(Path.GetTempPath(), "tls2-cs-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(dir);
        try
        {
            (string keyPath, string certPath) = MakeCertificate(dir);
            using var cert = X509Certificate2.CreateFromPemFile(certPath, keyPath);
            using var expected = X509Certificate2.CreateFromPem(File.ReadAllText(certPath));

            var listener = new TcpListener(IPAddress.Loopback, 0); // port 0: kernel picks a port
            listener.Start();
            try
            {
                int port = ((IPEndPoint)listener.LocalEndpoint).Port;
                var server = new Thread(() =>
                {
                    while (true)
                    {
                        TcpClient conn;
                        try { conn = listener.AcceptTcpClient(); }
                        catch (Exception) { return; } // listener stopped: program is done
                        new Thread(() => ServeOne(conn, cert)).Start();
                    }
                });
                server.Start();

                bool refused = false;
                try { Get(port, null); }
                catch (AuthenticationException) { refused = true; }
                if (!refused) throw new Exception("untrusting client was not refused");

                string response = Get(port, expected);
                int split = response.IndexOf("\r\n\r\n", StringComparison.Ordinal);
                string head = response.Substring(0, split);
                string body = response.Substring(split + 4);
                string hsts = "";
                foreach (string line in head.Split(new[] { "\r\n" }, StringSplitOptions.None))
                {
                    if (line.StartsWith("Strict-Transport-Security:", StringComparison.OrdinalIgnoreCase))
                        hsts = line.Substring("Strict-Transport-Security:".Length).Trim();
                }
                Console.WriteLine(body);
                Console.WriteLine($"hsts: {hsts}");
                Console.WriteLine("ok: trusting client verified the self-signed certificate; untrusting client refused it");
            }
            finally
            {
                listener.Stop();
            }
        }
        finally
        {
            Directory.Delete(dir, recursive: true);
        }
    }
}
```

```text
{"menu":["jollof","suya"],"tls":"TLSv1.3"}
hsts: max-age=31536000; includeSubDomains
ok: trusting client verified the self-signed certificate; untrusting client refused it
```

**Not run here:** no .NET SDK is installed on the machine this companion was checked on (`dotnet` is not found), so this example is shown unrun and the block above is its expected output, not a captured one. Its Python, Go and Java twins above produce exactly those three lines.

## Why there is no C section

Raw TLS in C means OpenSSL boilerplate: creating an `SSL_CTX`, loading the two PEM files into it, wrapping every accepted socket in an `SSL` object, driving the handshake by hand, and then doing the reads and writes through OpenSSL's calls instead of the socket calls — all with manual memory ownership, where a missed free or a double free is a crash or a leak. That is a large amount of machinery to say "load these two files and trust this one certificate", and none of it is this lesson's idea: the lesson is about which file is secret, what the client checks, and where TLS ends in production. A C section here would teach OpenSSL's C API with the certificate lesson as a passenger, so C is left out — contrast [[backend/02-networking-and-protocols/01-tcp-ip-1/in-other-languages|TCP/IP 1 in Other Languages]], where C needs no library because the socket calls themselves are the lesson. If you are writing C for real and need HTTPS, you will in practice write the same OpenSSL calls above, or use a library such as libcurl that wraps them.

## Check your understanding

1. Of the two files a TLS server needs, which one must never leave the server, and what happens to your identity if it leaks?
2. The client connects to the loopback address but asks for the name `localhost`. Why that combination, and what fails if it asks for the numeric address as the name instead?
3. In your language, what is the refusal called — the error type or message an untrusting client gets — and where in your code does it surface?
4. Your app sits behind a load balancer that terminates TLS. Without being told to trust the proxy, what does your app think every client's address is, and what danger appears if the app is also reachable directly?
5. What number gives HSTS a one-year life in seconds, and when would you add mutual TLS between two of your own services on top of plain server TLS?

<details>
<summary>Answers — after your attempt</summary>

1. The private key. Anyone holding it can prove they are the certificate's owner, so anyone holding it can impersonate your server convincingly — worse than losing the certificate, which is public anyway.
2. The dialled address only routes the bytes; the name is what the certificate is checked against. The certificate's subject alternative name says `DNS:localhost`, so asking for `localhost` passes the name check while the bytes go to loopback. Asking for the numeric address with endpoint identification on fails the name check even though the signature is valid.
3. Python raises `ssl.SSLCertVerificationError` from the client handshake; Go returns an error naming the unknown authority from `tls.Dial`; Java throws an `SSLHandshakeException` with a certificate cause from `startHandshake`; and C# throws `AuthenticationException` from `AuthenticateAsClient`. In each case it surfaces at handshake time, before any request bytes are exchanged.
4. The load balancer's address — it is the peer that opened the TCP connection to your app. The real client is in `X-Forwarded-For`, trusted only when the app is configured to trust the proxy. If the app is reachable directly as well, anyone can send that header themselves and spoof their address, defeating rate limits keyed on it.
5. 31536000 seconds (365 days × 24 × 60 × 60). Mutual TLS is for when the receiver must know which service is calling, not merely that the connection is private — for example a payments service accepting calls only from the orders service, where the caller's own certificate proves the caller.

</details>

## Practice — independent task

**In the language you'd most like to use after TypeScript:** rebuild the lesson's server from memory — generate the certificate, serve the menu JSON naming the negotiated TLS version, set the one-year HSTS header — then connect three ways: an untrusting client, a client told to trust this one certificate, and a trusting client that asks for the numeric loopback address as its name. Note what each attempt prints or throws.

**Done when:** the first is refused with your language's certificate error, the second returns the JSON with `"tls":"TLSv1.3"` and the HSTS header, the third fails on the name check, and you can point at the line in your code responsible for each outcome.

## Before moving on

You can put a certificate and its key in front of a server in your language, make a client trust exactly that certificate, and say where TLS ends in production.

**Recap.** The certificate is public, the private key is secret, and a self-signed certificate is trusted only when a client is told to trust that one certificate — in Python by a `cafile`, in Go by a certificate pool, in Java by a trust store, in Rust by a root store, and in C# by a thumbprint check. Every client still checks the name in the subject alternative name. Production moves the certificate to the load balancer, renews it automatically, forwards the original scheme and client address in headers you trust only from that proxy, and sometimes encrypts the last hop again with mutual TLS.

**Next.** Back to the course: [[backend/02-networking-and-protocols/07-dns/index|DNS]] — your server is encrypted, but Ada's phone still has to find it by name. Its companion in other languages is **not written yet**: the remaining Core 02 companions are a later batch, and [[backend/02-networking-and-protocols/05-tls-1/index|lesson 05]] and [[backend/02-networking-and-protocols/07-dns/index|lesson 07]] have no labs.

## Related
- [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2]] — the main lesson
- [[backend/02-networking-and-protocols/05-tls-1/index|TLS 1]] — the handshake and certificates this builds on
- [[backend/02-networking-and-protocols/07-dns/index|DNS]] — the next course lesson
- [[networking/12-tls-and-transport-security/index|Networking: TLS and Transport Security]] — the protocol in depth
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] — HSTS alongside the other security headers
