# REST, GraphQL and gRPC 1 in Other Languages

> **[Intermediate]** · A companion to [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1: One Menu, Three Shapes]], which asks one phone for one branch's menu three ways and then encodes a protobuf dish by hand. (REST is representational state transfer; GraphQL is a query language for APIs; gRPC is Google's Remote Procedure Calls system over HTTP/2.) Every language below asks for the same Yaba menu three ways — a URL per resource, one query to one URL, and one call with binary messages — and what changes is **that none of these languages ships GraphQL or gRPC in its standard library, so the second two shapes are hand-framed here to show exactly what travels on the wire**.

## Before you start

You can already:

- Read an HTTP request and response, and say what a JSON body looks like → [[backend/02-networking-and-protocols/04-http-internals-2/index|HTTP Internals 2: keep-alive, chunked bodies, HTTP/2 and HTTP/3]].
- Say what over-fetching and under-fetching mean, and predict the protobuf bytes for `{ id: 150, name: "Suya" }` → [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|the main lesson]]. Read §1, §2 and your languages.

After this lesson you will be able to:

1. Fetch the same menu over REST, GraphQL and gRPC in your language, and say what travels for each: field names as JSON text, exactly the asked fields as JSON text, or numbered tags as binary.
2. Encode a small protobuf message by hand — tag byte, varint, length-prefixed string — and say why it is 9 bytes where JSON is 24.
3. Say what a real GraphQL engine and a real gRPC stack add on top of the hand-framed shapes below, and what they cost.

## Think of it like this

You want lunch. In a REST restaurant there are separate counters: one for the menu, one for prices, one for photos. You walk to each one. In a GraphQL restaurant there is one counter and you hand over a written list — "jollof's name and price, and suya's name only" — and get exactly that on one tray. In a gRPC restaurant, you and the cook agreed a numbered code sheet in advance, so you just say "3, 7" and he knows it means "Yaba menu, with prices".

**Where the analogy stops working.** In real life the code sheet — the `.proto` file — has to be shared with every client before they can order at all, and changing it carelessly breaks old clients. That is the price of the short orders. The other stopping point is this companion's honesty: below, GraphQL is a hand-written field-name reader, not a GraphQL engine with a schema, resolvers and validation, and gRPC is hand-framed protobuf over HTTP/1.1, not generated stubs over HTTP/2. The wire bytes for the messages are the real ones; the parsing and transport machinery around them is the short version. §1 says plainly where each real stack takes over.

## 1. Three shapes, and where each language's library stops

| Language | REST: a URL per resource | GraphQL: one URL, client picks fields | gRPC: a call per method, binary messages |
|---|---|---|---|
| TypeScript — Node | any HTTP server; `GET /branches/yaba/menu` | a GraphQL library against a schema | generated stubs from `menu.proto`, over HTTP/2 |
| Python | `http.server` handler; `http.client` client | hand-read below; production uses a GraphQL library | hand-framed below; production uses generated stubs |
| Go | `net/http` mux and client | hand-read below; production uses a GraphQL library | hand-framed below; production uses generated stubs |
| Java | the JDK's built-in `com.sun.net.httpserver`; `java.net.http.HttpClient` | hand-read below; production uses a GraphQL library | hand-framed below; production uses generated stubs |
| Rust | hand-parsed HTTP/1.1 on `TcpListener` (production: `hyper` or Axum) | hand-read below over the same listener | hand-framed below over the same listener |
| C# | hand-parsed HTTP/1.1 on `TcpListener` (production: ASP.NET Core) | hand-read below; production uses a GraphQL library | hand-framed below; production uses generated stubs |

Three things are the same in every example below, because they are the lesson's definitions, not any language's choice. In REST **the server decides the fields**: the example menu carries `description`, `photo` and `vendorId` whether the phone wanted them or not — that surplus is over-fetching. In GraphQL **the client decides**: the same query with the `vendor` selection removed would return the bare menu, and the example servers honour exactly that difference, by reading the query text for the field names asked for. In gRPC **neither side sends field names**: the request here is the bytes for `MenuRequest { string branch = 1; }` — a tag byte, a length, then `yaba` — and the reply is the same numbered fields back, wrapped in gRPC's five-byte length prefix (one compression byte, then the message length in four big-endian bytes), which the client checks and strips by hand.

What genuinely changes is how much of the machinery your standard library gives you. Python, Go and Java give you a real HTTP server and client, so REST is a few lines of routing in each; reuse one client object (Python's `HTTPConnection`, Go's `http.Client`, Java's `HttpClient`) and its connection pool gives you HTTP keep-alive for the three calls. Rust and C# examples hand-parse the request head over a raw listener instead — not because their ecosystems lack HTTP servers (Rust has `hyper` and Axum; C# has ASP.NET Core's Kestrel), but because a one-file standard-library program has no framework project to stand in, and the hand parse shows the head-body split the lesson is built on. No language here has a GraphQL engine or gRPC stubs in its standard library: in production you generate gRPC client and server code from the `.proto` file, and you run a GraphQL library against a published schema with a resolver per field. The examples label that boundary where it sits, and keep the parts that are the lesson — the URLs, the query, the tag bytes — exact.

A last wire fact to carry away: the lab's dish `{ id: 150, name: "Suya" }` as JSON is the 24 bytes of `{"id":150,"name":"Suya"}`, with every field name written out as text in every message. As protobuf it is 9 bytes — `08` (field 1, a number), the varint `96 01` for 150, `12` (field 2, length-delimited), `04`, then the four bytes of `Suya` — because the names live once, in the `.proto` file both sides already share. On a menu of 200 dishes that is thousands of bytes per request, and a binary parser is faster than a JSON parser too. The cost, from the lesson: you cannot read protobuf with your eyes, a browser cannot call gRPC directly (it needs gRPC-Web through a proxy), and every client needs the generated code.

## Terms used in this lesson

1. **REST (representational state transfer)**: This is a style where each thing, a resource, has its own URL, and HTTP methods say what to do with it, such as a `GET` of the Yaba menu at its own path. The server decides which fields come back.
2. **GraphQL**: This is a query language for APIs. The server publishes a schema of types and fields, and the client sends one query, usually a POST to one URL, asking for exactly the fields it needs. A resolver function per field fetches each field's value.
3. **gRPC (gRPC Remote Procedure Calls)**: This is a style where the client calls named functions on the server, such as `GetMenu`, with messages in protobuf, over HTTP/2. Browsers need the gRPC-Web variant through a proxy.
4. **RPC (remote procedure call)**: This is calling a function that runs on another computer as if it were local. gRPC is RPC with a shared contract file and generated code on both sides.
5. **Protobuf (Protocol Buffers)**: This is Google's compact binary format. Messages are described in a `.proto` file with numbered fields, both sides generate code from it, and the field numbers — not the names — travel on the wire.
6. **Varint**: This is a number stored 7 bits per byte, lowest bits first, with the top bit set on every byte except the last to say more follows. The number 150 becomes the two bytes `96 01`.
7. **Over-fetching**: This is getting more data than you need in one response, such as a whole dish record with its photo and description when the screen wanted only the name and price.
8. **Under-fetching**: This is not getting enough in one request, so the client must make more — a menu with vendor ids, then one more request per vendor to learn their names.

## 2. Python

Python gives you both halves in the standard library: `http.server.ThreadingHTTPServer` routes the three paths, and one `http.client.HTTPConnection` reused across the three calls keeps the connection alive between them, which is the keep-alive lesson paying off inside this one. Two honest shortcuts sit in the handler. The GraphQL branch is not an engine: it reads the request body text for the word `vendor` and answers with or without vendor objects accordingly — a real GraphQL library would parse the query against a schema, validate it, and run a resolver per field, and part 2 of this lesson shows what those resolvers cost. The gRPC branch is hand-framed: the request and reply are protobuf bytes built and parsed by the helpers at the top, wrapped in the real five-byte gRPC length prefix, but carried over HTTP/1.1 with no generated stubs — in production `grpc` Python generates those stubs from `menu.proto` and speaks HTTP/2. The helpers mirror the lab's TypeScript exactly: a tag byte is `(field number << 3) | wire type`, numbers are varints, strings are length-delimited.

Save as `main.py`, run with `python3 main.py`. It serves all three shapes on port 0 from one handler tree and acts as its own client:

```python
import http.client
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MENU_REST = (
    '[{"id":150,"name":"Suya","price":2000,"description":"Spicy beef skewers",'
    '"photo":"/img/150.jpg","vendorId":3},'
    '{"id":151,"name":"Jollof rice","price":1500,"description":"...",'
    '"photo":"/img/151.jpg","vendorId":1}]'
)
MENU_GRAPHQL_FULL = (
    '{"data":{"branch":{"menu":['
    '{"name":"Suya","price":2000,"vendor":{"name":"Mallam Musa"}},'
    '{"name":"Jollof rice","price":1500,"vendor":{"name":"Mama Titi"}}]}}}'
)
MENU_GRAPHQL_BARE = (
    '{"data":{"branch":{"menu":[{"name":"Suya","price":2000},'
    '{"name":"Jollof rice","price":1500}]}}}'
)
DISHES = [(150, "Suya", 2000), (151, "Jollof rice", 1500)]


def varint(n: int) -> bytes:
    out = bytearray()
    while n > 0x7F:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def read_varint(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    shift = 0
    while True:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, pos
        shift += 7


def field_varint(number: int, value: int) -> bytes:
    return varint((number << 3) | 0) + varint(value)


def field_bytes(number: int, data: bytes) -> bytes:
    return varint((number << 3) | 2) + varint(len(data)) + data


def encode_dish(dish_id: int, name: str) -> bytes:  # the lab's dish: id and name only
    return field_varint(1, dish_id) + field_bytes(2, name.encode("utf-8"))


def encode_full_dish(dish_id: int, name: str, price: int) -> bytes:
    return encode_dish(dish_id, name) + field_varint(3, price)


def decode_branch(data: bytes) -> str:
    pos = 0
    while pos < len(data):
        tag, pos = read_varint(data, pos)
        if tag >> 3 == 1 and tag & 7 == 2:
            size, pos = read_varint(data, pos)
            return data[pos:pos + size].decode("utf-8")
        break
    return ""


def decode_dishes(data: bytes) -> list[tuple[int, str, int]]:
    dishes = []
    pos = 0
    while pos < len(data):
        tag, pos = read_varint(data, pos)
        size, pos = read_varint(data, pos)
        sub = data[pos:pos + size]
        pos += size
        dish_id, price, name = 0, 0, ""
        at = 0
        while at < len(sub):
            inner, at = read_varint(sub, at)
            if inner & 7 == 0:
                value, at = read_varint(sub, at)
                if inner >> 3 == 1:
                    dish_id = value
                elif inner >> 3 == 3:
                    price = value
            else:
                size2, at = read_varint(sub, at)
                if inner >> 3 == 2:
                    name = sub[at:at + size2].decode("utf-8")
                at += size2
        dishes.append((dish_id, name, price))
    return dishes


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_args):  # keep the program's output to its prints
        pass

    def send_body(self, body: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_body(self) -> bytes:
        return self.rfile.read(int(self.headers.get("Content-Length", "0")))

    def do_GET(self) -> None:
        if self.path == "/branches/yaba/menu":
            self.send_body(MENU_REST.encode("utf-8"), "application/json")
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        body = self.read_body()
        if self.path == "/graphql":
            # Not a GraphQL engine: this teaching server reads the query text
            # for the field names it was asked for, and no deeper.
            text = MENU_GRAPHQL_FULL if b"vendor" in body else MENU_GRAPHQL_BARE
            self.send_body(text.encode("utf-8"), "application/json")
        elif self.path == "/Menu/GetMenu":
            branch = decode_branch(body)
            message = b""
            if branch == "yaba":
                for dish_id, name, price in DISHES:
                    message += field_bytes(1, encode_full_dish(dish_id, name, price))
            framed = b"\x00" + len(message).to_bytes(4, "big") + message
            self.send_body(framed, "application/grpc")
        else:
            self.send_error(404)


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)  # port 0: kernel picks a port
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        conn.request("GET", "/branches/yaba/menu", headers={"Accept": "application/json"})
        rest = conn.getresponse().read().decode("utf-8")

        query = '{"query":"{ branch(id: \\"yaba\\") { menu { name price vendor { name } } } }"}'
        conn.request("POST", "/graphql", body=query,
                     headers={"Content-Type": "application/json"})
        graphql = conn.getresponse().read().decode("utf-8")

        request = field_bytes(1, b"yaba")  # MenuRequest { string branch = 1; }
        conn.request("POST", "/Menu/GetMenu", body=request,
                     headers={"Content-Type": "application/grpc"})
        framed = conn.getresponse().read()
    finally:
        conn.close()
        server.shutdown()
        server.server_close()

    assert framed[0] == 0 and int.from_bytes(framed[1:5], "big") == len(framed) - 5
    dishes = decode_dishes(framed[5:])
    grpc_line = "; ".join(f"{name} {price}" for _id, name, price in dishes)

    dish_bytes = encode_dish(150, "Suya")  # the lab's hand encoding
    hex_bytes = " ".join(f"{b:02x}" for b in dish_bytes)
    print(f"REST: {rest}")
    print(f"GraphQL: {graphql}")
    print(f"gRPC: {grpc_line}")
    print(f"protobuf: {hex_bytes} ({len(dish_bytes)} bytes) vs JSON 24 bytes")
    print("ok: one menu in three shapes")


if __name__ == "__main__":
    main()
```

```text
REST: [{"id":150,"name":"Suya","price":2000,"description":"Spicy beef skewers","photo":"/img/150.jpg","vendorId":3},{"id":151,"name":"Jollof rice","price":1500,"description":"...","photo":"/img/151.jpg","vendorId":1}]
GraphQL: {"data":{"branch":{"menu":[{"name":"Suya","price":2000,"vendor":{"name":"Mallam Musa"}},{"name":"Jollof rice","price":1500,"vendor":{"name":"Mama Titi"}}]}}}
gRPC: Suya 2000; Jollof rice 1500
protobuf: 08 96 01 12 04 53 75 79 61 (9 bytes) vs JSON 24 bytes
ok: one menu in three shapes
```

**Verified here:** `python3 main.py` — checked with Python 3.14.10. The three responses arrive over the one reused connection; the lab's byte prediction (`08 96 01 12 04 53 75 79 61`) is reproduced exactly.

## 3. Go

Go's `net/http` is the same shape with goroutines: a `ServeMux` routes the three paths, one shared `http.Client` pools its connections for keep-alive, and the client calls look like function calls instead of request plumbing. The two honest shortcuts are identical to Python's, because there is no GraphQL or gRPC in the standard library to reach for: the GraphQL handler reads the query text for `vendor`, and the gRPC handler builds and parses protobuf bytes by hand under the dimension of the real five-byte prefix, served — labelled plainly in the code — as `application/grpc` over HTTP/1.1 rather than generated stubs over HTTP/2. Where Go differs from Python is only in plumbing: `io.ReadAll` drains each body, `binary.BigEndian` writes the length prefix, and the varint loop is the lab's loop with `byte` arithmetic. A production Go service would generate the gRPC stubs with `protoc` and run a GraphQL library in front of resolvers; part 2 shows what those resolvers then cost.

Save as `main.go`, run with `go run main.go`:

```go
package main

import (
	"bytes"
	"encoding/binary"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"strings"
)

const menuRest = `[{"id":150,"name":"Suya","price":2000,"description":"Spicy beef skewers","photo":"/img/150.jpg","vendorId":3},{"id":151,"name":"Jollof rice","price":1500,"description":"...","photo":"/img/151.jpg","vendorId":1}]`
const menuGraphQLFull = `{"data":{"branch":{"menu":[{"name":"Suya","price":2000,"vendor":{"name":"Mallam Musa"}},{"name":"Jollof rice","price":1500,"vendor":{"name":"Mama Titi"}}]}}}`
const menuGraphQLBare = `{"data":{"branch":{"menu":[{"name":"Suya","price":2000},{"name":"Jollof rice","price":1500}]}}}`

var dishes = []struct {
	id    int
	name  string
	price int
}{{150, "Suya", 2000}, {151, "Jollof rice", 1500}}

func varint(n int) []byte {
	var out []byte
	for n > 0x7f {
		out = append(out, byte(n&0x7f)|0x80)
		n >>= 7
	}
	return append(out, byte(n))
}

func readVarint(data []byte, pos int) (int, int) {
	value, shift := 0, uint(0)
	for {
		b := data[pos]
		pos++
		value |= int(b&0x7f) << shift
		if b&0x80 == 0 {
			return value, pos
		}
		shift += 7
	}
}

func fieldVarint(number, value int) []byte {
	return append(varint((number<<3)|0), varint(value)...)
}

func fieldBytes(number int, data []byte) []byte {
	out := varint((number << 3) | 2)
	out = append(out, varint(len(data))...)
	return append(out, data...)
}

func encodeDish(id int, name string) []byte { // the lab's dish: id and name only
	out := fieldVarint(1, id)
	return append(out, fieldBytes(2, []byte(name))...)
}

func encodeFullDish(id int, name string, price int) []byte {
	out := encodeDish(id, name)
	return append(out, fieldVarint(3, price)...)
}

func decodeBranch(data []byte) string {
	tag, pos := readVarint(data, 0)
	if tag>>3 == 1 && tag&7 == 2 {
		size, pos := readVarint(data, pos)
		return string(data[pos : pos+size])
	}
	return ""
}

func decodeDishes(data []byte) string {
	var parts []string
	pos := 0
	for pos < len(data) {
		_, pos = readVarint(data, pos)
		var size int
		size, pos = readVarint(data, pos)
		sub := data[pos : pos+size]
		pos += size
		name, price := "", 0
		at := 0
		for at < len(sub) {
			inner, at2 := readVarint(sub, at)
			at = at2
			if inner&7 == 0 {
				value, at3 := readVarint(sub, at)
				at = at3
				if inner>>3 == 3 {
					price = value
				}
			} else {
				size2, at3 := readVarint(sub, at)
				at = at3
				if inner>>3 == 2 {
					name = string(sub[at : at+size2])
				}
				at += size2
			}
		}
		parts = append(parts, fmt.Sprintf("%s %d", name, price))
	}
	return strings.Join(parts, "; ")
}

func writeBody(w http.ResponseWriter, body []byte, contentType string) {
	w.Header().Set("Content-Type", contentType)
	w.Header().Set("Content-Length", fmt.Sprint(len(body)))
	w.Write(body)
}

func main() {
	mux := http.NewServeMux()
	mux.HandleFunc("/branches/yaba/menu", func(w http.ResponseWriter, r *http.Request) {
		writeBody(w, []byte(menuRest), "application/json")
	})
	mux.HandleFunc("/graphql", func(w http.ResponseWriter, r *http.Request) {
		body, _ := io.ReadAll(r.Body)
		// Not a GraphQL engine: this teaching server reads the query text
		// for the field names it was asked for, and no deeper.
		text := menuGraphQLBare
		if bytes.Contains(body, []byte("vendor")) {
			text = menuGraphQLFull
		}
		writeBody(w, []byte(text), "application/json")
	})
	mux.HandleFunc("/Menu/GetMenu", func(w http.ResponseWriter, r *http.Request) {
		body, _ := io.ReadAll(r.Body)
		var message []byte
		if decodeBranch(body) == "yaba" {
			for _, d := range dishes {
				message = append(message, fieldBytes(1, encodeFullDish(d.id, d.name, d.price))...)
			}
		}
		framed := []byte{0}
		var length [4]byte
		binary.BigEndian.PutUint32(length[:], uint32(len(message)))
		framed = append(framed, length[:]...)
		framed = append(framed, message...)
		writeBody(w, framed, "application/grpc")
	})

	listener, err := net.Listen("tcp", "127.0.0.1:0") // port 0: kernel picks a port
	if err != nil {
		log.Fatal(err)
	}
	go http.Serve(listener, mux)
	base := "http://" + listener.Addr().String()
	client := &http.Client{} // one client: its transport pools the connections

	resp, err := client.Get(base + "/branches/yaba/menu")
	if err != nil {
		log.Fatal(err)
	}
	rest, _ := io.ReadAll(resp.Body)
	resp.Body.Close()

	query := `{"query":"{ branch(id: \"yaba\") { menu { name price vendor { name } } } }"}`
	resp, err = client.Post(base+"/graphql", "application/json", strings.NewReader(query))
	if err != nil {
		log.Fatal(err)
	}
	graphql, _ := io.ReadAll(resp.Body)
	resp.Body.Close()

	request := fieldBytes(1, []byte("yaba")) // MenuRequest { string branch = 1; }
	resp, err = client.Post(base+"/Menu/GetMenu", "application/grpc", bytes.NewReader(request))
	if err != nil {
		log.Fatal(err)
	}
	framed, _ := io.ReadAll(resp.Body)
	resp.Body.Close()
	listener.Close()

	if framed[0] != 0 || binary.BigEndian.Uint32(framed[1:5]) != uint32(len(framed)-5) {
		log.Fatal("bad gRPC length prefix")
	}
	dishBytes := encodeDish(150, "Suya") // the lab's hand encoding
	var hexBytes []string
	for _, b := range dishBytes {
		hexBytes = append(hexBytes, fmt.Sprintf("%02x", b))
	}
	fmt.Printf("REST: %s\n", rest)
	fmt.Printf("GraphQL: %s\n", graphql)
	fmt.Printf("gRPC: %s\n", decodeDishes(framed[5:]))
	fmt.Printf("protobuf: %s (%d bytes) vs JSON 24 bytes\n", strings.Join(hexBytes, " "), len(dishBytes))
	fmt.Println("ok: one menu in three shapes")
}
```

```text
REST: [{"id":150,"name":"Suya","price":2000,"description":"Spicy beef skewers","photo":"/img/150.jpg","vendorId":3},{"id":151,"name":"Jollof rice","price":1500,"description":"...","photo":"/img/151.jpg","vendorId":1}]
GraphQL: {"data":{"branch":{"menu":[{"name":"Suya","price":2000,"vendor":{"name":"Mallam Musa"}},{"name":"Jollof rice","price":1500,"vendor":{"name":"Mama Titi"}}]}}}
gRPC: Suya 2000; Jollof rice 1500
protobuf: 08 96 01 12 04 53 75 79 61 (9 bytes) vs JSON 24 bytes
ok: one menu in three shapes
```

**Verified here:** `go run main.go` — checked with Go 1.26. One deliberate Go detail: inside the decode loop the size is declared with `var size int` before assignment, because a short declaration there would shadow the outer cursor and restart the walk — the compiler will not warn you.

## 4. Java

Java is the one language here whose HTTP server is part of the JDK itself: `com.sun.net.httpserver.HttpServer` has shipped with every modern JDK as a built-in module, and `java.net.http.HttpClient` is its client counterpart, pooling connections internally when one client instance is reused — building a new `HttpClient` per call throws the pool away, the same keep-alive warning as the chunked lesson. Contexts route the three paths; `sendResponseHeaders(status, body.length)` sets the content length for you. The honest shortcuts are the same two: the GraphQL context reads the query text for `vendor` instead of running resolvers against a schema (production Java uses a GraphQL library), and the gRPC context parses and builds protobuf bytes by hand under the real length prefix over HTTP/1.1 (production Java generates stubs from `menu.proto` and speaks HTTP/2). The varint helpers differ from the lab only in mechanics: bytes are signed in Java, so the read loop masks with `& 0xff` before shifting.

Save as `Api1.java`, run with `javac Api1.java && java Api1`:

```java
import com.sun.net.httpserver.HttpServer;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.net.InetAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

public final class Api1 {
    static final String MENU_REST = "[{\"id\":150,\"name\":\"Suya\",\"price\":2000,"
            + "\"description\":\"Spicy beef skewers\",\"photo\":\"/img/150.jpg\",\"vendorId\":3},"
            + "{\"id\":151,\"name\":\"Jollof rice\",\"price\":1500,\"description\":\"...\","
            + "\"photo\":\"/img/151.jpg\",\"vendorId\":1}]";
    static final String MENU_GRAPHQL_FULL = "{\"data\":{\"branch\":{\"menu\":["
            + "{\"name\":\"Suya\",\"price\":2000,\"vendor\":{\"name\":\"Mallam Musa\"}},"
            + "{\"name\":\"Jollof rice\",\"price\":1500,\"vendor\":{\"name\":\"Mama Titi\"}}]}}}";
    static final String MENU_GRAPHQL_BARE = "{\"data\":{\"branch\":{\"menu\":["
            + "{\"name\":\"Suya\",\"price\":2000},{\"name\":\"Jollof rice\",\"price\":1500}]}}}";
    static final int[][] DISHES = {{150, 2000}, {151, 1500}};
    static final String[] NAMES = {"Suya", "Jollof rice"};

    static byte[] varint(int n) {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        while (n > 0x7f) {
            out.write((n & 0x7f) | 0x80);
            n >>= 7;
        }
        out.write(n);
        return out.toByteArray();
    }

    static int[] readVarint(byte[] data, int pos) {
        int value = 0;
        int shift = 0;
        while (true) {
            int b = data[pos++] & 0xff;
            value |= (b & 0x7f) << shift;
            if ((b & 0x80) == 0) return new int[] {value, pos};
            shift += 7;
        }
    }

    static byte[] concat(byte[] a, byte[] b) {
        byte[] out = new byte[a.length + b.length];
        System.arraycopy(a, 0, out, 0, a.length);
        System.arraycopy(b, 0, out, a.length, b.length);
        return out;
    }

    static byte[] fieldVarint(int number, int value) {
        return concat(varint((number << 3) | 0), varint(value));
    }

    static byte[] fieldBytes(int number, byte[] data) {
        return concat(concat(varint((number << 3) | 2), varint(data.length)), data);
    }

    static byte[] encodeDish(int id, String name) { // the lab's dish: id and name only
        return concat(fieldVarint(1, id), fieldBytes(2, name.getBytes(StandardCharsets.UTF_8)));
    }

    static byte[] encodeFullDish(int id, String name, int price) {
        return concat(encodeDish(id, name), fieldVarint(3, price));
    }

    static String decodeBranch(byte[] data) {
        int[] tag = readVarint(data, 0);
        if ((tag[0] >> 3) == 1 && (tag[0] & 7) == 2) {
            int[] size = readVarint(data, tag[1]);
            return new String(data, size[1], size[0], StandardCharsets.UTF_8);
        }
        return "";
    }

    static String decodeDishes(byte[] data) {
        List<String> parts = new ArrayList<>();
        int pos = 0;
        while (pos < data.length) {
            int[] size = readVarint(data, readVarint(data, pos)[1]);
            int start = size[1];
            int at = start;
            int end = start + size[0];
            String name = "";
            int price = 0;
            while (at < end) {
                int[] inner = readVarint(data, at);
                at = inner[1];
                if ((inner[0] & 7) == 0) {
                    int[] value = readVarint(data, at);
                    at = value[1];
                    if ((inner[0] >> 3) == 3) price = value[0];
                } else {
                    int[] size2 = readVarint(data, at);
                    at = size2[1];
                    if ((inner[0] >> 3) == 2) {
                        name = new String(data, at, size2[0], StandardCharsets.UTF_8);
                    }
                    at += size2[0];
                }
            }
            parts.add(name + " " + price);
            pos = end;
        }
        return String.join("; ", parts);
    }

    static void send(com.sun.net.httpserver.HttpExchange exchange, byte[] body, String contentType)
            throws IOException {
        exchange.getResponseHeaders().set("Content-Type", contentType);
        exchange.sendResponseHeaders(200, body.length);
        exchange.getResponseBody().write(body);
        exchange.close();
    }

    public static void main(String[] args) throws Exception {
        HttpServer server = HttpServer.create(
                new java.net.InetSocketAddress(InetAddress.getLoopbackAddress(), 0), 0);
        server.createContext("/branches/yaba/menu", exchange ->
                send(exchange, MENU_REST.getBytes(StandardCharsets.UTF_8), "application/json"));
        server.createContext("/graphql", exchange -> {
            byte[] body = exchange.getRequestBody().readAllBytes();
            // Not a GraphQL engine: this teaching server reads the query text
            // for the field names it was asked for, and no deeper.
            String text = new String(body, StandardCharsets.UTF_8).contains("vendor")
                    ? MENU_GRAPHQL_FULL : MENU_GRAPHQL_BARE;
            send(exchange, text.getBytes(StandardCharsets.UTF_8), "application/json");
        });
        server.createContext("/Menu/GetMenu", exchange -> {
            byte[] body = exchange.getRequestBody().readAllBytes();
            ByteArrayOutputStream message = new ByteArrayOutputStream();
            if (decodeBranch(body).equals("yaba")) {
                for (int i = 0; i < NAMES.length; i++) {
                    message.write(fieldBytes(1, encodeFullDish(DISHES[i][0], NAMES[i], DISHES[i][1])));
                }
            }
            byte[] payload = message.toByteArray();
            ByteArrayOutputStream framed = new ByteArrayOutputStream();
            framed.write(0);
            framed.write(payload.length >>> 24);
            framed.write(payload.length >>> 16);
            framed.write(payload.length >>> 8);
            framed.write(payload.length);
            framed.write(payload);
            send(exchange, framed.toByteArray(), "application/grpc");
        });
        server.setExecutor(java.util.concurrent.Executors.newCachedThreadPool(runnable -> {
            Thread thread = new Thread(runnable);
            thread.setDaemon(true); // a pooled non-daemon thread would keep this program alive
            return thread;
        }));
        server.start();
        String base = "http://127.0.0.1:" + server.getAddress().getPort(); // port 0: kernel picked it

        HttpClient client = HttpClient.newHttpClient(); // one client: it pools connections
        String rest = client.send(HttpRequest.newBuilder(URI.create(base + "/branches/yaba/menu")).GET().build(),
                HttpResponse.BodyHandlers.ofString()).body();

        String query = "{\"query\":\"{ branch(id: \\\"yaba\\\") { menu { name price vendor { name } } } }\"}";
        String graphql = client.send(HttpRequest.newBuilder(URI.create(base + "/graphql"))
                        .POST(HttpRequest.BodyPublishers.ofString(query))
                        .header("Content-Type", "application/json").build(),
                HttpResponse.BodyHandlers.ofString()).body();

        byte[] request = fieldBytes(1, "yaba".getBytes(StandardCharsets.UTF_8)); // MenuRequest branch = 1
        byte[] framed = client.send(HttpRequest.newBuilder(URI.create(base + "/Menu/GetMenu"))
                        .POST(HttpRequest.BodyPublishers.ofByteArray(request))
                        .header("Content-Type", "application/grpc").build(),
                HttpResponse.BodyHandlers.ofByteArray()).body();
        server.stop(0);

        if (framed[0] != 0 || framed.length - 5
                != ((framed[1] & 0xff) << 24 | (framed[2] & 0xff) << 16 | (framed[3] & 0xff) << 8 | (framed[4] & 0xff))) {
            throw new AssertionError("bad gRPC length prefix");
        }
        byte[] dishBytes = encodeDish(150, "Suya"); // the lab's hand encoding
        StringBuilder hex = new StringBuilder();
        for (byte b : dishBytes) hex.append(String.format("%02x ", b));
        System.out.println("REST: " + rest);
        System.out.println("GraphQL: " + graphql);
        System.out.println("gRPC: " + decodeDishes(java.util.Arrays.copyOfRange(framed, 5, framed.length)));
        System.out.println("protobuf: " + hex.toString().trim() + " (" + dishBytes.length + " bytes) vs JSON 24 bytes");
        System.out.println("ok: one menu in three shapes");
    }
}
```

```text
REST: [{"id":150,"name":"Suya","price":2000,"description":"Spicy beef skewers","photo":"/img/150.jpg","vendorId":3},{"id":151,"name":"Jollof rice","price":1500,"description":"...","photo":"/img/151.jpg","vendorId":1}]
GraphQL: {"data":{"branch":{"menu":[{"name":"Suya","price":2000,"vendor":{"name":"Mallam Musa"}},{"name":"Jollof rice","price":1500,"vendor":{"name":"Mama Titi"}}]}}}
gRPC: Suya 2000; Jollof rice 1500
protobuf: 08 96 01 12 04 53 75 79 61 (9 bytes) vs JSON 24 bytes
ok: one menu in three shapes
```

**Verified here:** `javac Api1.java && java Api1` — checked with Java 21.0.13. The built-in server needs an explicit executor for concurrent handlers; the default executor would still answer these sequential calls, but a real handler set should not share one thread.

## 5. Rust

Rust has no HTTP server and no HTTP client in the standard library — `TcpListener` and `TcpStream` are the whole network story, as in [[backend/02-networking-and-protocols/01-tcp-ip-1/in-other-languages|TCP/IP 1 in Other Languages]] — so this example hand-parses HTTP/1.1 requests over the listener: read until the blank line ends the head, read `Content-Length` more bytes for the body, route on the path, answer with a head and a counted body, close. That is more code than the other sections and it is labelled as what it is: a teaching parse, where production Rust puts `hyper` (or Axum above it) on exactly this listener and lets the library parse. The GraphQL and gRPC branches keep the same honesty boundary as everywhere else — a field-name text check for the query, and hand-built protobuf under the real five-byte prefix — with no crate API invented to fill the gap. The byte helpers are the lab's loop in Rust dress: `u64` arithmetic, a cursor passed by mutable reference, and `String::from_utf8_lossy` where bytes become text.

Save as `main.rs`, run with `rustc main.rs -o main && ./main`:

```rust
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::thread;

const MENU_REST: &str = "[{\"id\":150,\"name\":\"Suya\",\"price\":2000,\"description\":\"Spicy beef skewers\",\"photo\":\"/img/150.jpg\",\"vendorId\":3},{\"id\":151,\"name\":\"Jollof rice\",\"price\":1500,\"description\":\"...\",\"photo\":\"/img/151.jpg\",\"vendorId\":1}]";
const MENU_GRAPHQL_FULL: &str = "{\"data\":{\"branch\":{\"menu\":[{\"name\":\"Suya\",\"price\":2000,\"vendor\":{\"name\":\"Mallam Musa\"}},{\"name\":\"Jollof rice\",\"price\":1500,\"vendor\":{\"name\":\"Mama Titi\"}}]}}}";
const MENU_GRAPHQL_BARE: &str = "{\"data\":{\"branch\":{\"menu\":[{\"name\":\"Suya\",\"price\":2000},{\"name\":\"Jollof rice\",\"price\":1500}]}}}";
const DISHES: [(i64, &str, i64); 2] = [(150, "Suya", 2000), (151, "Jollof rice", 1500)];

fn varint(mut n: u64) -> Vec<u8> {
    let mut out = Vec::new();
    while n > 0x7f {
        out.push((n & 0x7f) as u8 | 0x80);
        n >>= 7;
    }
    out.push(n as u8);
    out
}

fn read_varint(data: &[u8], pos: &mut usize) -> u64 {
    let (mut value, mut shift) = (0u64, 0u32);
    loop {
        let byte = data[*pos];
        *pos += 1;
        value |= ((byte & 0x7f) as u64) << shift;
        if byte & 0x80 == 0 {
            return value;
        }
        shift += 7;
    }
}

fn field_varint(number: u64, value: u64) -> Vec<u8> {
    let mut out = varint((number << 3) | 0);
    out.extend(varint(value));
    out
}

fn field_bytes(number: u64, data: &[u8]) -> Vec<u8> {
    let mut out = varint((number << 3) | 2);
    out.extend(varint(data.len() as u64));
    out.extend_from_slice(data);
    out
}

fn encode_dish(id: u64, name: &str) -> Vec<u8> {
    // the lab's dish: id and name only
    let mut out = field_varint(1, id);
    out.extend(field_bytes(2, name.as_bytes()));
    out
}

fn encode_full_dish(id: u64, name: &str, price: u64) -> Vec<u8> {
    let mut out = encode_dish(id, name);
    out.extend(field_varint(3, price));
    out
}

fn decode_branch(data: &[u8]) -> String {
    let mut pos = 0;
    let tag = read_varint(data, &mut pos);
    if tag >> 3 == 1 && tag & 7 == 2 {
        let size = read_varint(data, &mut pos) as usize;
        return String::from_utf8_lossy(&data[pos..pos + size]).into_owned();
    }
    String::new()
}

fn decode_dishes(data: &[u8]) -> String {
    let mut parts = Vec::new();
    let mut pos = 0;
    while pos < data.len() {
        let _tag = read_varint(data, &mut pos);
        let size = read_varint(data, &mut pos) as usize;
        let end = pos + size;
        let (mut name, mut price) = (String::new(), 0u64);
        while pos < end {
            let inner = read_varint(data, &mut pos);
            if inner & 7 == 0 {
                let value = read_varint(data, &mut pos);
                if inner >> 3 == 3 {
                    price = value;
                }
            } else {
                let size2 = read_varint(data, &mut pos) as usize;
                if inner >> 3 == 2 {
                    name = String::from_utf8_lossy(&data[pos..pos + size2]).into_owned();
                }
                pos += size2;
            }
        }
        parts.push(format!("{name} {price}"));
    }
    parts.join("; ")
}

fn read_request(mut stream: &TcpStream) -> Option<(String, String, Vec<u8>)> {
    let mut data = Vec::new();
    let mut buf = [0u8; 4096];
    loop {
        match stream.read(&mut buf) {
            Ok(0) | Err(_) => return None,
            Ok(n) => {
                data.extend_from_slice(&buf[..n]);
                if let Some(head_end) = data.windows(4).position(|w| w == b"\r\n\r\n") {
                    let head = String::from_utf8_lossy(&data[..head_end]).into_owned();
                    let length: usize = head
                        .lines()
                        .find_map(|line| {
                            line.to_lowercase()
                                .strip_prefix("content-length:")
                                .and_then(|v| v.trim().parse().ok())
                        })
                        .unwrap_or(0);
                    if data.len() >= head_end + 4 + length {
                        let first = head.lines().next()?.to_string();
                        let mut parts = first.split(' ');
                        let method = parts.next()?.to_string();
                        let path = parts.next()?.to_string();
                        return Some((method, path, data[head_end + 4..].to_vec()));
                    }
                }
            }
        }
    }
}

fn respond(mut stream: TcpStream) {
    let Some((_method, path, body)) = read_request(&stream) else { return };
    let (payload, content_type): (Vec<u8>, &str) = if path == "/branches/yaba/menu" {
        (MENU_REST.as_bytes().to_vec(), "application/json")
    } else if path == "/graphql" {
        // Not a GraphQL engine: this teaching server reads the query text
        // for the field names it was asked for, and no deeper.
        let text = if body.windows(6).any(|w| w == b"vendor") {
            MENU_GRAPHQL_FULL
        } else {
            MENU_GRAPHQL_BARE
        };
        (text.as_bytes().to_vec(), "application/json")
    } else if path == "/Menu/GetMenu" {
        let mut message = Vec::new();
        if decode_branch(&body) == "yaba" {
            for (id, name, price) in DISHES {
                message.extend(field_bytes(1, &encode_full_dish(id as u64, name, price as u64)));
            }
        }
        let mut framed = vec![0u8];
        framed.extend((message.len() as u32).to_be_bytes());
        framed.extend(message);
        (framed, "application/grpc")
    } else {
        return;
    };
    let head = format!(
        "HTTP/1.1 200 OK\r\nContent-Type: {content_type}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
        payload.len()
    );
    let _ = stream.write_all(head.as_bytes());
    let _ = stream.write_all(&payload);
}

fn http_request(addr: std::net::SocketAddr, method: &str, path: &str, body: &[u8]) -> Vec<u8> {
    let mut stream = TcpStream::connect(addr).expect("connect");
    let head = format!(
        "{method} {path} HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
        body.len()
    );
    stream.write_all(head.as_bytes()).expect("write head");
    stream.write_all(body).expect("write body");
    let mut data = Vec::new();
    stream.read_to_end(&mut data).expect("read response");
    let head_end = data.windows(4).position(|w| w == b"\r\n\r\n").expect("head end");
    data[head_end + 4..].to_vec()
}

fn main() {
    let listener = TcpListener::bind("127.0.0.1:0").expect("bind"); // port 0: kernel picks a port
    let addr = listener.local_addr().expect("local addr");
    let server = thread::spawn(move || {
        for stream in listener.incoming() {
            let Ok(stream) = stream else { break };
            thread::spawn(move || respond(stream));
        }
    });

    let rest = http_request(addr, "GET", "/branches/yaba/menu", b"");
    let query = b"{\"query\":\"{ branch(id: \\\"yaba\\\") { menu { name price vendor { name } } } }\"}";
    let graphql = http_request(addr, "POST", "/graphql", query);
    // MenuRequest { string branch = 1; } — the tag, length and "yaba" are all that travel.
    let request = field_bytes(1, b"yaba");
    let framed = http_request(addr, "POST", "/Menu/GetMenu", &request);
    drop(server);

    assert_eq!(framed[0], 0);
    assert_eq!(u32::from_be_bytes([framed[1], framed[2], framed[3], framed[4]]) as usize, framed.len() - 5);
    let dish_bytes = encode_dish(150, "Suya"); // the lab's hand encoding
    let hex: Vec<String> = dish_bytes.iter().map(|b| format!("{b:02x}")).collect();
    println!("REST: {}", String::from_utf8_lossy(&rest));
    println!("GraphQL: {}", String::from_utf8_lossy(&graphql));
    println!("gRPC: {}", decode_dishes(&framed[5..]));
    println!("protobuf: {} ({} bytes) vs JSON 24 bytes", hex.join(" "), dish_bytes.len());
    println!("ok: one menu in three shapes");
}
```

```text
REST: [{"id":150,"name":"Suya","price":2000,"description":"Spicy beef skewers","photo":"/img/150.jpg","vendorId":3},{"id":151,"name":"Jollof rice","price":1500,"description":"...","photo":"/img/151.jpg","vendorId":1}]
GraphQL: {"data":{"branch":{"menu":[{"name":"Suya","price":2000,"vendor":{"name":"Mallam Musa"}},{"name":"Jollof rice","price":1500,"vendor":{"name":"Mama Titi"}}]}}}
gRPC: Suya 2000; Jollof rice 1500
protobuf: 08 96 01 12 04 53 75 79 61 (9 bytes) vs JSON 24 bytes
ok: one menu in three shapes
```

**Verified here:** `rustc main.rs -o main && ./main` — checked with Rust 1.96.0. The client closes each request (`Connection: close`), so one connection per call is the hand parse's simplification; the pooled, multiplexed version is the framework's job, as §1 says.

## 6. C#

C#'s production answer to all three shapes is ASP.NET Core: Kestrel serves REST, a GraphQL library fronts resolvers, and generated gRPC stubs ride HTTP/2 — but none of that fits in one console file, so this example does what the Rust section does and says so: a `TcpListener` server that hand-parses the request head and `Content-Length` body, with a real `HttpClient` (one instance, pooled, as C# HTTP guidance insists — never one per call) making the three calls. The two honest shortcuts match the other sections exactly: the GraphQL branch reads the query text for `vendor`, and the gRPC branch builds and parses protobuf bytes by hand under the five-byte prefix, labelled `application/grpc` over HTTP/1.1 instead of generated stubs over HTTP/2. The byte helpers are the lab's loop with C# mechanics — `List<byte>` accumulators, tuple returns from the varint reader, and one deliberate wart: `BitConverter` writes little-endian, so the four length bytes are reversed into the big-endian order gRPC framing uses.

Save as `Program.cs` (any modern .NET project: `dotnet new console`, replace its `Program.cs`, then `dotnet run`):

```csharp
using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Http;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

static class Program
{
    const string MenuRest = "[{\"id\":150,\"name\":\"Suya\",\"price\":2000,\"description\":\"Spicy beef skewers\",\"photo\":\"/img/150.jpg\",\"vendorId\":3},{\"id\":151,\"name\":\"Jollof rice\",\"price\":1500,\"description\":\"...\",\"photo\":\"/img/151.jpg\",\"vendorId\":1}]";
    const string MenuGraphQLFull = "{\"data\":{\"branch\":{\"menu\":[{\"name\":\"Suya\",\"price\":2000,\"vendor\":{\"name\":\"Mallam Musa\"}},{\"name\":\"Jollof rice\",\"price\":1500,\"vendor\":{\"name\":\"Mama Titi\"}}]}}}";
    const string MenuGraphQLBare = "{\"data\":{\"branch\":{\"menu\":[{\"name\":\"Suya\",\"price\":2000},{\"name\":\"Jollof rice\",\"price\":1500}]}}}";
    static readonly (int Id, string Name, int Price)[] Dishes = { (150, "Suya", 2000), (151, "Jollof rice", 1500) };

    static byte[] Varint(int n)
    {
        var outBytes = new List<byte>();
        while (n > 0x7f) { outBytes.Add((byte)((n & 0x7f) | 0x80)); n >>= 7; }
        outBytes.Add((byte)n);
        return outBytes.ToArray();
    }

    static (int Value, int Pos) ReadVarint(byte[] data, int pos)
    {
        int value = 0, shift = 0;
        while (true)
        {
            int b = data[pos++];
            value |= (b & 0x7f) << shift;
            if ((b & 0x80) == 0) return (value, pos);
            shift += 7;
        }
    }

    static byte[] FieldVarint(int number, int value) => Concat(Varint((number << 3) | 0), Varint(value));

    static byte[] Concat(List<byte> a, byte[] b)
    {
        var outBytes = new List<byte>(a);
        outBytes.AddRange(b);
        return outBytes.ToArray();
    }

    static byte[] Concat(byte[] a, byte[] b)
    {
        var outBytes = new List<byte>(a);
        outBytes.AddRange(b);
        return outBytes.ToArray();
    }

    static byte[] FieldBytes(int number, byte[] data) =>
        Concat(Concat(Varint((number << 3) | 2), Varint(data.Length)), data);

    static byte[] EncodeDish(int id, string name) => // the lab's dish: id and name only
        Concat(FieldVarint(1, id), FieldBytes(2, Encoding.UTF8.GetBytes(name)));

    static byte[] EncodeFullDish(int id, string name, int price) =>
        Concat(EncodeDish(id, name), FieldVarint(3, price));

    static string DecodeBranch(byte[] data)
    {
        (int tag, int pos) = ReadVarint(data, 0);
        if ((tag >> 3) == 1 && (tag & 7) == 2)
        {
            (int size, pos) = ReadVarint(data, pos);
            return Encoding.UTF8.GetString(data, pos, size);
        }
        return "";
    }

    static string DecodeDishes(byte[] data)
    {
        var parts = new List<string>();
        int pos = 0;
        while (pos < data.Length)
        {
            (_, pos) = ReadVarint(data, pos);
            (int size, pos) = ReadVarint(data, pos);
            int end = pos + size;
            string name = "";
            int price = 0;
            while (pos < end)
            {
                (int inner, pos) = ReadVarint(data, pos);
                if ((inner & 7) == 0)
                {
                    (int value, pos) = ReadVarint(data, pos);
                    if ((inner >> 3) == 3) price = value;
                }
                else
                {
                    (int size2, pos) = ReadVarint(data, pos);
                    if ((inner >> 3) == 2) name = Encoding.UTF8.GetString(data, pos, size2);
                    pos += size2;
                }
            }
            parts.Add(name + " " + price);
        }
        return string.Join("; ", parts);
    }

    static void Respond(TcpClient conn)
    {
        using (conn)
        {
            NetworkStream stream = conn.GetStream();
            var data = new List<byte>();
            byte[] buf = new byte[4096];
            string path = "";
            byte[] body = Array.Empty<byte>();
            while (true)
            {
                int n = stream.Read(buf, 0, buf.Length);
                if (n <= 0) return;
                data.AddRange(new ArraySegment<byte>(buf, 0, n));
                string text = Encoding.Latin1.GetString(data.ToArray());
                int headEnd = text.IndexOf("\r\n\r\n", StringComparison.Ordinal);
                if (headEnd < 0) continue;
                string head = text.Substring(0, headEnd);
                int length = 0;
                foreach (string line in head.Split(new[] { "\r\n" }, StringSplitOptions.None))
                {
                    if (line.StartsWith("Content-Length:", StringComparison.OrdinalIgnoreCase))
                        length = int.Parse(line.Substring("Content-Length:".Length).Trim());
                }
                if (data.Count < headEnd + 4 + length) continue;
                path = head.Split(' ')[1];
                body = data.GetRange(headEnd + 4, length).ToArray();
                break;
            }

            byte[] payload;
            string contentType;
            if (path == "/branches/yaba/menu")
            {
                payload = Encoding.UTF8.GetBytes(MenuRest);
                contentType = "application/json";
            }
            else if (path == "/graphql")
            {
                // Not a GraphQL engine: this teaching server reads the query text
                // for the field names it was asked for, and no deeper.
                string text = Encoding.UTF8.GetString(body).Contains("vendor")
                    ? MenuGraphQLFull : MenuGraphQLBare;
                payload = Encoding.UTF8.GetBytes(text);
                contentType = "application/json";
            }
            else if (path == "/Menu/GetMenu")
            {
                var message = new List<byte>();
                if (DecodeBranch(body) == "yaba")
                {
                    foreach ((int id, string name, int price) in Dishes)
                        message.AddRange(FieldBytes(1, EncodeFullDish(id, name, price)));
                }
                var framed = new List<byte> { 0 };
                framed.AddRange(BitConverter.GetBytes(message.Count));
                framed.Reverse(1, 4); // little-endian BitConverter to big-endian length
                framed.AddRange(message);
                payload = framed.ToArray();
                contentType = "application/grpc";
            }
            else return;

            string head = $"HTTP/1.1 200 OK\r\nContent-Type: {contentType}\r\n"
                + $"Content-Length: {payload.Length}\r\nConnection: close\r\n\r\n";
            byte[] headBytes = Encoding.ASCII.GetBytes(head);
            stream.Write(headBytes, 0, headBytes.Length);
            stream.Write(payload, 0, payload.Length);
            stream.Flush();
        }
    }

    static async Task Main()
    {
        var listener = new TcpListener(IPAddress.Loopback, 0); // port 0: kernel picks a port
        listener.Start();
        int port = ((IPEndPoint)listener.LocalEndpoint).Port;
        var server = new Thread(() =>
        {
            while (true)
            {
                TcpClient conn;
                try { conn = listener.AcceptTcpClient(); }
                catch (Exception) { return; }
                new Thread(() => Respond(conn)).Start();
            }
        });
        server.Start();
        string baseUrl = $"http://127.0.0.1:{port}";

        using var client = new HttpClient(); // one client: it pools connections
        string rest = await client.GetStringAsync(baseUrl + "/branches/yaba/menu");

        string query = "{\"query\":\"{ branch(id: \\\"yaba\\\") { menu { name price vendor { name } } } }\"}";
        string graphql = await client.PostAsync(baseUrl + "/graphql",
            new StringContent(query, Encoding.UTF8, "application/json")).Result.Content.ReadAsStringAsync();

        byte[] request = FieldBytes(1, Encoding.UTF8.GetBytes("yaba")); // MenuRequest branch = 1
        var grpcReq = new ByteArrayContent(request);
        grpcReq.Headers.Add("Content-Type", "application/grpc");
        byte[] framed = await client.PostAsync(baseUrl + "/Menu/GetMenu", grpcReq).Result.Content.ReadAsByteArrayAsync();
        listener.Stop();

        if (framed[0] != 0 || framed.Length - 5
            != (framed[1] << 24 | framed[2] << 16 | framed[3] << 8 | framed[4]))
            throw new Exception("bad gRPC length prefix");
        byte[] dishBytes = EncodeDish(150, "Suya"); // the lab's hand encoding
        var hex = new List<string>();
        foreach (byte b in dishBytes) hex.Add(b.ToString("x2"));
        Console.WriteLine($"REST: {rest}");
        Console.WriteLine($"GraphQL: {graphql}");
        Console.WriteLine($"gRPC: {DecodeDishes(framed[5..])}");
        Console.WriteLine($"protobuf: {string.Join(" ", hex)} ({dishBytes.Length} bytes) vs JSON 24 bytes");
        Console.WriteLine("ok: one menu in three shapes");
    }
}
```

```text
REST: [{"id":150,"name":"Suya","price":2000,"description":"Spicy beef skewers","photo":"/img/150.jpg","vendorId":3},{"id":151,"name":"Jollof rice","price":1500,"description":"...","photo":"/img/151.jpg","vendorId":1}]
GraphQL: {"data":{"branch":{"menu":[{"name":"Suya","price":2000,"vendor":{"name":"Mallam Musa"}},{"name":"Jollof rice","price":1500,"vendor":{"name":"Mama Titi"}}]}}}
gRPC: Suya 2000; Jollof rice 1500
protobuf: 08 96 01 12 04 53 75 79 61 (9 bytes) vs JSON 24 bytes
ok: one menu in three shapes
```

**Not run here:** no .NET SDK is installed on the machine this companion was checked on (`dotnet` is not found), so this example is shown unrun and the block above is its expected output, not a captured one. Its Python, Go, Java and Rust twins above produce exactly those five lines from the same hand-built bytes.

## Why there is no C section

A C version of the bytes alone would be short — the varint loop and the tag arithmetic are a dozen lines of `unsigned char` work, and they would reproduce the lab's nine bytes exactly. What C has no standard-library answer for is everything around those bytes in this lesson: an HTTP server to carry the REST shape, a client that reuses connections, and any protobuf or GraphQL machinery at all. Hand-rolling HTTP head parsing plus buffer management in C would bury the lesson — which is about *choosing a shape* and seeing what each shape puts on the wire — under manual memory code, and the gRPC branch would still be hand-framed bytes with no generated-stub story to point at. C is therefore left out here deliberately; contrast [[backend/02-networking-and-protocols/01-tcp-ip-1/in-other-languages|TCP/IP 1 in Other Languages]], where C is the home ground because socket calls are the standard library. In production C services reach for libraries such as libcurl for HTTP and generated protobuf C code — real options, but tours of other people's libraries rather than this lesson's idea.

## Check your understanding

1. Three requests, three addresses: REST asks `/branches/yaba/menu`, GraphQL asks one shared URL, gRPC asks `/Menu/GetMenu`. Why does only the middle one carry the choice of fields in its body?
2. Encode the number 300 as a protobuf varint. What are the two bytes, in hexadecimal?
3. The dish `{ id: 150, name: "Suya" }` is 24 bytes as JSON and 9 bytes as protobuf. Which bytes disappeared, and where do the field names live instead?
4. A phone screen calls `GET /orders`, then `GET /riders/{id}` once per order to show each rider's name. What is that problem called, and how does the GraphQL shape avoid it?
5. A browser app wants to call your gRPC service directly. What stands in the way, and what is the standard workaround?

<details>
<summary>Answers — after your attempt</summary>

1. REST's URL names the resource and the server fixed the response fields when it wrote that endpoint, so choice lives in versioned endpoints or query options. GraphQL put the choice in the query body at one URL, so the client picks fields per request. gRPC's path names the method, and the choice was fixed earlier still, in the shared `.proto` contract.
2. `ac 02`. The low 7 bits of 300 are decimal 44, hexadecimal `2c`; more follows, so set the top bit for `ac`. The remaining bits are `10` binary, the byte `02`.
3. The repeated field-name text (`"id":` and `"name":` with their quotes and punctuation) and the decimal spelling of the number. Protobuf sends one tag byte per field instead, because both sides already share the `.proto` file where the names and numbers are defined once.
4. Under-fetching: one request did not return enough, so the client makes many more. GraphQL avoids it by letting the one query ask for orders and each rider's name together, at the price the next lesson counts — one hidden query per rider unless a batch loader intervenes.
5. Browsers cannot speak the HTTP/2 framing and binary messages gRPC needs, and they have no generated stub. The standard workaround is gRPC-Web to a proxy that translates browser calls into real gRPC calls — one more moving part to run and secure.

</details>

## Practice — independent task

**In the language you'd most like to use after TypeScript:** write the lab's encoder from memory, then predict — on paper, before running anything — the protobuf bytes for `{ id: 1, name: "Moi" }`, and run it to check. Then change one thing in your three-shapes program: make the GraphQL query drop the `vendor` selection, and confirm the answer shrinks to name and price only while the REST answer does not change at all.

**Done when:** your predicted bytes for the Moi dish match the run (`08 07 12 03 4d 6f 69`), and you can say which bytes JSON repeats in every message that protobuf writes only once.

## Before moving on

You have put the same menu request into three shapes in your language, and encoded the binary one by hand.

**Recap.** REST gives each resource a URL and lets the server choose the fields, which is simple, cacheable and prone to over- and under-fetching. GraphQL sends every query to one URL and lets the client choose exactly the fields, which removes both fetching problems and hides work behind resolvers. gRPC calls named methods with protobuf messages — numbered tag bytes and varints instead of field names — which is the smallest on the wire and needs generated code and HTTP/2 end to end. None of the standard libraries here ships the second or third stack; the hand-framed versions above show their wire shapes honestly.

**Next.** Back to the course: [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|REST, GraphQL and gRPC 2: What Each One Costs, and Choosing]] — and its companion in other languages is [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/in-other-languages|REST, GraphQL and gRPC 2 in Other Languages]], written.

## Related
- [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1]] — the main lesson
- [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/in-other-languages|REST, GraphQL and gRPC 2 in Other Languages]] — what each shape costs, counted
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing REST resources and status codes well
- [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|Express: GraphQL]] and [[backend/frameworks/express/06-other-ways-to-talk/054-grpc-1|Express: gRPC]] — building both for the Mama Put API
