# HTTP Internals 2 in Other Languages

> **[Intermediate]** · A companion to [[backend/02-networking-and-protocols/04-http-internals-2/index|HTTP Internals 2: keep-alive, chunked bodies, HTTP/2 and HTTP/3]], which writes chunked encoding by hand in TypeScript and watches Node switch to it. (HTTP is the Hypertext Transfer Protocol; version 1.1 here.) The wire format below is identical in every language — a size in hexadecimal, the bytes, repeat, then `0` — and what changes is **that in real code you almost never write those sizes: your framework does, as soon as you stream a body whose length you do not know yet**.

## Before you start

You can already:

- Explain keep-alive, read and write a chunked body, and say what HTTP/2 multiplexing and HTTP/3 each fix → [[backend/02-networking-and-protocols/04-http-internals-2/index|the main lesson]].
- Read code in at least one language below. Read §1, §2 and your languages.

After this lesson you will be able to:

1. Encode and decode a chunked body by hand in your language, sizes in hexadecimal.
2. Say, for your language, what makes a framework choose chunked over `Content-Length`, and what you call to force the first chunk out.
3. Reuse one HTTP client for keep-alive instead of building one per call, and say why that matters more in your language than the others.

## Think of it like this

A radio announcer reading a long news bulletin whose total length she does not know in advance: she cannot write "40 pages follow" at the top, because she has not counted. Instead she reads a paragraph, pauses, reads the next — and the listener who missed the start never needs the total, only the knowledge that each piece is finished and the bulletin ends when she stops. Chunked encoding is the pausing, with each piece's size announced so the listener can tell a pause from the end.

**Where the analogy stops working.** A listener hears the pauses. A TCP receiver hears only bytes, so every pause must be *labelled* — size line, bytes, CRLF — and the end labelled `0`. If a size is wrong, the receiver does not mishear a word, it misreads the structure of everything after it.

## 1. Streaming a body, and reusing a connection

Keep-alive and chunked bodies are both "the framework's job" in real code, but the trigger differs by language:

| Language | Chunked/streaming happens when… | You force a chunk out with… | Reuse one client for keep-alive |
|---|---|---|---|
| TypeScript — Node | you `write` before `end`, no `Content-Length` set | the write itself flushes | `fetch` pools by default |
| Python | you return an iterator/generator of body pieces (frameworks), or write with `Transfer-Encoding: chunked` by hand | flushing the response stream (framework-dependent) | one `http.client.HTTPConnection` object, reused |
| Go | you write to `ResponseWriter` without setting `Content-Length` | `http.Flusher.Flush()` | one `http.Client` value, reused (its transport pools) |
| Java | `sendResponseHeaders(status, 0)` on the JDK server, or a streaming framework body | flushing the response body stream | one `java.net.http.HttpClient` instance (it pools internally) |
| Rust | you hand `hyper` a body stream of frames, piece by piece | yielding the next frame | one `hyper`/`reqwest` client (clone it; it pools) |
| C# | you write to the ASP.NET Core response body without a length | flushing the body stream | one static `HttpClient` (or `IHttpClientFactory`); never one per request |

Two rows carry a warning the others do not. In C#, creating a new `HttpClient` per call is *the* classic keep-alive bug: each client holds its own connection pool, and sockets pile up in TIME_WAIT — the cure is one long-lived client, usually behind `IHttpClientFactory`. In Go the same shape applies more gently: a zero-value `http.Client` is fine to share and its `Transport` pools connections, which is what makes reuse automatic — defeating it means building a fresh `Transport` per call, which almost nobody does by accident.

HTTP/2 and HTTP/3 sit above all of this, unchanged by language: Go's `net/http` speaks HTTP/2 to clients over encrypted connections without code changes, Java's `HttpClient` supports HTTP/2, Kestrel speaks HTTP/2 and HTTP/3, and in Rust and Python the support comes from the framework (`hyper`, or an ASGI server) rather than the standard library. HTTP/3 runs over QUIC (a transport on UDP — User Datagram Protocol) and is terminated at the edge in most deployments, for the same reason as the main lesson describes: your handlers see the same requests either way.

## Terms used in this lesson

1. **Keep-alive**: This is reusing one TCP connection for many requests in sequence. It is the HTTP/1.1 default: a connection stays open unless a side says `Connection: close`.
2. **Chunked transfer encoding**: This is sending a body in pieces, each preceded by its size in hexadecimal and followed by CRLF, ending with a `0` size. The total length is never declared, which is the point.
3. **Hexadecimal**: This is counting in base 16, digits `0`–`9` then `a`–`f`. `c` is 12, `10` is 16, `1a` is 26 — and a chunk size counts *bytes*, as in [[backend/02-networking-and-protocols/03-http-internals-1/index|HTTP Internals 1]].
4. **Multiplexing**: This is HTTP/2's carrying of many request–response exchanges at once over one connection, each piece tagged with a stream number so answers can arrive out of order.
5. **Stream**: This is one request and its response inside an HTTP/2 or HTTP/3 connection, identified by its number so frames can interleave.
6. **Head-of-line blocking**: This is one slow or lost item at the front of a queue holding up everything behind it — on HTTP/1.1, the requests behind a slow response; on HTTP/2 over TCP, every stream behind one lost packet.
7. **QUIC (Quick UDP Internet Connections)**: This is the transport under HTTP/3, built on UDP (User Datagram Protocol). It recovers lost packets per stream, so one loss delays only its own stream, not the whole connection.

## 2. Python

By hand, chunked encoding is bytes arithmetic: format each piece's byte length with `:x`, frame it, and let a `0` piece end the body. Decoding is the main lesson's TypeScript loop with `int(..., 16)` parsing the size line. In real code you would rarely write either: a framework streaming response (an iterator of pieces) is sent chunked by the server for you, and a manually written `raw` socket response is the only place the sizes are yours. For keep-alive as a *client*, reuse one `http.client.HTTPConnection` object and call `request` on it repeatedly — each call on the same object reuses the same socket, and you must read each response to its end before the next request, which is HTTP/1.1's one-at-a-time rule in code form.

Save as `main.py`, run with `python3 main.py`. It prints the wire bytes with `repr`, so the CRLFs stay visible instead of becoming line breaks:

```python
def encode_chunked(parts: list[str]) -> bytes:
    out = bytearray()
    for part in parts:
        data = part.encode("utf-8")
        out += f"{len(data):x}\r\n".encode("ascii")  # size in hexadecimal, in bytes
        out += data
        out += b"\r\n"
    out += b"0\r\n\r\n"  # a zero-size chunk ends the body
    return bytes(out)


def decode_chunked(wire: bytes) -> bytes:
    body = bytearray()
    at = 0
    while True:
        line_end = wire.index(b"\r\n", at)
        size = int(wire[at:line_end].decode("ascii"), 16)
        if size == 0:
            return bytes(body)
        start = line_end + 2
        body += wire[start:start + size]
        at = start + size + 2  # skip the bytes and their trailing CRLF


def main() -> None:
    wire = encode_chunked(["Jollof rice ", "is ready"])
    decoded = decode_chunked(wire)
    assert wire == b"c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n", wire
    assert decoded == b"Jollof rice is ready", decoded
    print(f"wire: {wire!r}")
    print(decoded.decode("utf-8"))
    print("ok: chunk sizes are hexadecimal byte counts, and 0 ends the body")


if __name__ == "__main__":
    main()
```

```text
wire: b'c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n'
Jollof rice is ready
ok: chunk sizes are hexadecimal byte counts, and 0 ends the body
```

**Verified here:** `python3 main.py` — checked with Python 3.14.10.

## 3. Go

By hand: `fmt.Fprintf(&out, "%x\r\n", len(part))` — again `len` is bytes, and `%x` is the hexadecimal the wire wants. In a real `net/http` handler you write none of this: if you never set `Content-Length`, the server sends your body chunked, and calling `Flush()` on the `http.Flusher` (the response writer implements it) pushes the headers and the first chunk out immediately — that flush is exactly the pause in the announcer analogy, made explicit. Without the flush, Go may buffer your first pieces until it has enough to matter, or the handler returns.

Save as `main.go`, run with `go run main.go`. `%q` prints the wire string with its `\r\n` escapes visible:

```go
package main

import (
	"fmt"
	"strconv"
	"strings"
)

func encodeChunked(parts []string) string {
	var out strings.Builder
	for _, part := range parts {
		fmt.Fprintf(&out, "%x\r\n", len(part)) // size in hexadecimal, in bytes
		out.WriteString(part)
		out.WriteString("\r\n")
	}
	out.WriteString("0\r\n\r\n") // a zero-size chunk ends the body
	return out.String()
}

func decodeChunked(wire string) string {
	var body strings.Builder
	at := 0
	for {
		lineEnd := strings.Index(wire[at:], "\r\n")
		if lineEnd < 0 {
			panic("incomplete chunk size line")
		}
		lineEnd += at
		size, err := strconv.ParseInt(wire[at:lineEnd], 16, 64)
		if err != nil {
			panic("bad chunk size")
		}
		if size == 0 {
			return body.String()
		}
		start := lineEnd + 2
		body.WriteString(wire[start : start+int(size)])
		at = start + int(size) + 2 // skip the bytes and their trailing CRLF
	}
}

func main() {
	wire := encodeChunked([]string{"Jollof rice ", "is ready"})
	decoded := decodeChunked(wire)
	if wire != "c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n" {
		panic(fmt.Sprintf("wire = %q", wire))
	}
	if decoded != "Jollof rice is ready" {
		panic(fmt.Sprintf("decoded = %q", decoded))
	}
	fmt.Printf("wire: %q\n", wire)
	fmt.Println(decoded)
	fmt.Println("ok: chunk sizes are hexadecimal byte counts, and 0 ends the body")
}
```

```text
wire: "c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n"
Jollof rice is ready
ok: chunk sizes are hexadecimal byte counts, and 0 ends the body
```

**Verified here:** `go run main.go` — checked with Go 1.26.

## 4. Java

By hand, `Integer.toHexString` gives the size line and `parseInt(..., 16)` reads it back; the byte-count caveat from [[backend/02-networking-and-protocols/03-http-internals-1/index|HTTP Internals 1]] applies to the size, so the example counts UTF-8 bytes, not `String.length()`. In real code on the JDK's built-in server, `sendResponseHeaders(status, 0)` chooses chunked encoding (a positive length means `Content-Length`, `-1` means no body), and flushing the exchange's response stream is what pushes each piece out as it is produced; streaming frameworks do the same over a servlet-style response. As a client, one `java.net.http.HttpClient` instance pools its connections for keep-alive — building one per call throws the pool away.

Save as `Chunked.java`, run with `javac Chunked.java && java Chunked`:

```java
import java.nio.charset.StandardCharsets;
import java.util.List;

public final class Chunked {
    static byte[] encodeChunked(List<String> parts) {
        StringBuilder out = new StringBuilder();
        for (String part : parts) {
            int size = part.getBytes(StandardCharsets.UTF_8).length; // bytes, not chars
            out.append(Integer.toHexString(size)).append("\r\n");
            out.append(part).append("\r\n");
        }
        out.append("0\r\n\r\n"); // a zero-size chunk ends the body
        return out.toString().getBytes(StandardCharsets.UTF_8);
    }

    static String decodeChunked(byte[] wire) {
        String text = new String(wire, StandardCharsets.UTF_8);
        StringBuilder body = new StringBuilder();
        int at = 0;
        for (;;) {
            int lineEnd = text.indexOf("\r\n", at);
            if (lineEnd < 0) throw new IllegalArgumentException("incomplete chunk size line");
            int size = Integer.parseInt(text.substring(at, lineEnd), 16);
            if (size == 0) return body.toString();
            int start = lineEnd + 2;
            body.append(text, start, start + size);
            at = start + size + 2; // skip the bytes and their trailing CRLF
        }
    }

    public static void main(String[] args) {
        byte[] wire = encodeChunked(List.of("Jollof rice ", "is ready"));
        String decoded = decodeChunked(wire);
        String wireText = new String(wire, StandardCharsets.UTF_8);
        if (!wireText.equals("c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n")) {
            throw new AssertionError(wireText);
        }
        if (!decoded.equals("Jollof rice is ready")) throw new AssertionError(decoded);
        String escaped = wireText.replace("\r", "\\r").replace("\n", "\\n");
        System.out.println("wire: \"" + escaped + "\"");
        System.out.println(decoded);
        System.out.println("ok: chunk sizes are hexadecimal byte counts, and 0 ends the body");
    }
}
```

```text
wire: "c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n"
Jollof rice is ready
ok: chunk sizes are hexadecimal byte counts, and 0 ends the body
```

**Verified here:** `javac Chunked.java && java Chunked` — checked with Java 21.0.13. The printed wire line is built by escaping the real CRLFs to `\r` and `\n` text, so the chunk structure stays on one line.

## 5. Rust

By hand, `format!("{:x}\r\n", part.len())` is the size line, with `part.len()` counting UTF-8 bytes, and `usize::from_str_radix(.., 16)` parsing it back — the decoder walks byte offsets, which is safe here because it slices the whole `&str` at ASCII boundaries it just found. This is also genuinely how Rust HTTP works at the bottom: the standard library has no HTTP, so `hyper` (and Axum above it) takes your body as a *stream* of frames and writes exactly these size lines underneath HTTP/1.1, or binary frames underneath HTTP/2. Yielding the next frame is Rust's version of Go's `Flush()`: nothing is sent until you produce a piece.

Save as `main.rs`, run with `rustc main.rs -o main && ./main`. `{wire:?}` prints the debug form, CRLFs escaped:

```rust
fn encode_chunked(parts: &[&str]) -> String {
    let mut out = String::new();
    for part in parts {
        out += &format!("{:x}\r\n", part.len()); // size in hexadecimal, in bytes
        out += part;
        out += "\r\n";
    }
    out += "0\r\n\r\n"; // a zero-size chunk ends the body
    out
}

fn decode_chunked(wire: &str) -> String {
    let mut body = String::new();
    let mut at = 0;
    loop {
        let line_end = wire[at..]
            .find("\r\n")
            .map(|i| i + at)
            .expect("incomplete chunk size line");
        let size = usize::from_str_radix(&wire[at..line_end], 16).expect("bad chunk size");
        if size == 0 {
            return body;
        }
        let start = line_end + 2;
        body += &wire[start..start + size];
        at = start + size + 2; // skip the bytes and their trailing CRLF
    }
}

fn main() {
    let wire = encode_chunked(&["Jollof rice ", "is ready"]);
    let decoded = decode_chunked(&wire);
    assert_eq!(wire, "c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n");
    assert_eq!(decoded, "Jollof rice is ready");
    println!("wire: {wire:?}");
    println!("{decoded}");
    println!("ok: chunk sizes are hexadecimal byte counts, and 0 ends the body");
}
```

```text
wire: "c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n"
Jollof rice is ready
ok: chunk sizes are hexadecimal byte counts, and 0 ends the body
```

**Verified here:** `rustc main.rs -o main && ./main` — checked with Rust 1.96.0.

## 6. C#

By hand, `size.ToString("x")` writes the hexadecimal size and `Convert.ToInt32(.., 16)` reads it back, counting UTF-8 bytes for the size exactly as in [[backend/02-networking-and-protocols/03-http-internals-1/index|HTTP Internals 1]]. In ASP.NET Core you never write a size: a handler that writes to `Response.Body` in pieces, without a `Content-Length`, is sent chunked under HTTP/1.1 and as frames under HTTP/2, and flushing the body stream is what sends the piece you just wrote. The keep-alive warning from §1 is the one to take away: one long-lived `HttpClient` (in practice via `IHttpClientFactory`, which hands out clients backed by a shared, pooled handler), never `new HttpClient()` per call — that is the C# way to rediscover the main lesson's TIME_WAIT pile-up.

Save as `Program.cs` (any modern .NET project: `dotnet new console`, replace its `Program.cs`, then `dotnet run`):

```csharp
using System;
using System.Collections.Generic;
using System.Text;

static class Program
{
    static byte[] EncodeChunked(List<string> parts)
    {
        var outText = new StringBuilder();
        foreach (string part in parts)
        {
            int size = Encoding.UTF8.GetByteCount(part); // bytes, not characters
            outText.Append(size.ToString("x")).Append("\r\n"); // hexadecimal
            outText.Append(part).Append("\r\n");
        }
        outText.Append("0\r\n\r\n"); // a zero-size chunk ends the body
        return Encoding.UTF8.GetBytes(outText.ToString());
    }

    static string DecodeChunked(byte[] wire)
    {
        string text = Encoding.UTF8.GetString(wire);
        var body = new StringBuilder();
        int at = 0;
        for (;;)
        {
            int lineEnd = text.IndexOf("\r\n", at, StringComparison.Ordinal);
            if (lineEnd < 0) throw new Exception("incomplete chunk size line");
            int size = Convert.ToInt32(text.Substring(at, lineEnd - at), 16);
            if (size == 0) return body.ToString();
            int start = lineEnd + 2;
            body.Append(text.Substring(start, size));
            at = start + size + 2; // skip the bytes and their trailing CRLF
        }
    }

    static void Main()
    {
        byte[] wire = EncodeChunked(new List<string> { "Jollof rice ", "is ready" });
        string decoded = DecodeChunked(wire);
        string wireText = Encoding.UTF8.GetString(wire);
        if (wireText != "c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n")
        {
            throw new Exception($"wire = {wireText}");
        }
        if (decoded != "Jollof rice is ready") throw new Exception($"decoded = {decoded}");
        string escaped = wireText.Replace("\r", "\\r").Replace("\n", "\\n");
        Console.WriteLine($"wire: \"{escaped}\"");
        Console.WriteLine(decoded);
        Console.WriteLine("ok: chunk sizes are hexadecimal byte counts, and 0 ends the body");
    }
}
```

```text
wire: "c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n"
Jollof rice is ready
ok: chunk sizes are hexadecimal byte counts, and 0 ends the body
```

**Not run here:** no .NET SDK is installed on the machine this companion was checked on (`dotnet` is not found), so this example is shown unrun and the block above is its expected output, not a captured one. The escaped wire line matches, byte for byte, what the Go, Java and Rust examples above printed when run.

## Why there is no C section

The codec itself would be ten lines of `sprintf("%zx\r\n", strlen(part))` and `strtoul(.., 16)` — and that brevity is the trap in the reasoning: chunked bytes are the *easy* part of this lesson in C. Keep-alive connection pooling, HTTP/2 framing and HTTP/3 over QUIC are each entire libraries (`nghttp3`, `libcurl`, and friends), none of them in a standard library C does not have for HTTP. A C section here would be a tour of other people's libraries, not of this lesson's idea, so C is left out — contrast [[backend/02-networking-and-protocols/01-tcp-ip-1/in-other-languages|TCP/IP 1 in Other Languages]], where C needs no library because socket calls are the standard library.

## Check your understanding

1. A chunk holds 26 bytes. What size line goes in front of it, and why hexadecimal rather than decimal?
2. Your handler knows the first half of a report now and the rest in five seconds. In Go, what two calls stream it chunked? In C#, what do you simply not set?
3. A C# service creates `new HttpClient()` on every request to a payment API. Calls degrade into timeouts over an hour. What is piling up, and what is the fix?
4. On one HTTP/1.1 keep-alive connection, a phone makes 4 requests, each 50 ms round trip, server instant. How long until all four answers are back (handshake ignored), and what changes under HTTP/2?
5. HTTP/2 removes the queue waiting for the previous answer. What queue does it keep, and what removes that one?

<details>
<summary>Answers — after your attempt</summary>

1. `1a` — 26 in base 16 is `1a` (1×16 + 10, and 10 is `a`). Hexadecimal is compact for large sizes and is what HTTP/1.1 chunked specifies; the receiver parses base 16, so the choice is convention baked into the protocol, not mathematics.
2. In Go: write the first half with no `Content-Length` set, then `Flush()` (via `http.Flusher`) to send it as a chunk now; the rest follows the same way. In C#: do not set `Content-Length` — write to the body stream in pieces and flush; ASP.NET Core sends chunked.
3. Sockets in TIME_WAIT. Each per-request `HttpClient` owns a private pool, so connections are never reused, the handshake is paid every time, and closed connections strand their local ports for a minute or two. The fix is one long-lived client — typically `IHttpClientFactory` — shared, so its pool reuses a few connections.
4. 200 ms: four round trips in a row on the one connection. Under HTTP/2 the four are multiplexed as streams on that connection, so the answer time is about one round trip, 50 ms, plus server time.
5. The TCP queue. All HTTP/2 streams share one ordered byte stream, so one lost packet stalls every stream until it is resent. HTTP/3 over QUIC recovers loss per stream, so only the stream that lost the packet waits.

</details>

## Practice — independent task

**In the language you'd most like to use after TypeScript:** write the chunked encoder and decoder from memory (sizes in hexadecimal, `0` ends the body, sizes count bytes), then use your language's real HTTP stack to stream the same two pieces — `Jollof rice ` now, `is ready` after a short pause — and capture the raw response (`curl --raw` against your server, or a raw socket read in a test). Compare the framework's size lines with yours.

**Done when:** your codec round-trips the two pieces, your streamed response shows `c`, `8` and the terminating `0` (or frames carrying the same pieces under HTTP/2), and you can say which call in your code made the framework choose chunked.

## Before moving on

You can frame a streamed body by hand, you know what makes a framework do it for you, and you will reuse one client instead of minting one per call.

**Recap.** HTTP/1.1 sends a body of unknown length as labelled pieces — hexadecimal size, bytes, CRLF, ending in `0` — and reuses the connection afterwards unless told to close. Frameworks choose chunked the moment you stream without a length (Go's `Flush`, ASP.NET Core's body stream, a Rust frame stream, a Java response flush), and each language has one client object it expects you to share. HTTP/2 multiplexes streams over its one TCP connection; HTTP/3 moves the streams onto QUIC so loss stops being a queue.

**Next.** Back to the course: [[backend/02-networking-and-protocols/05-tls-1/index|TLS 1]] — every byte so far has crossed in plain text. Its companion in other languages is **not written yet**: the remaining Core 02 companions are a later batch, and this companion is the last of the first batch ([[backend/02-networking-and-protocols/01-tcp-ip-1/index|lesson 01]]–[[backend/02-networking-and-protocols/04-http-internals-2/index|lesson 04]]).

## Related
- [[backend/02-networking-and-protocols/04-http-internals-2/index|HTTP Internals 2]] — the main lesson
- [[backend/02-networking-and-protocols/03-http-internals-1/in-other-languages|HTTP Internals 1 in Other Languages]] — the wire shape this streaming sits inside
- [[networking/11-http-evolution/index|Networking: HTTP and Its Evolution]] — HTTP/1.0 to HTTP/3 in depth
- [[networking/13-quic-and-modern-transport|Networking: QUIC and Modern Transport]] — how QUIC does reliability per stream
