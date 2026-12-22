# Real-time 5 in Other Languages

> **[Advanced]** · A companion to [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5: Scaling WebSockets Across Servers]], which shows a broadcast that works on one server silently breaking on two, and fixes it by publishing every event to a shared channel that each server replays to its own screens. The main lesson's lab stands in for Redis with an in-process bus — two server objects, a handful of screen objects, no sockets — and every language here follows it exactly: same broken broadcast, same fix, same slow-screen cut-off, and what changes is **how your language holds a set of subscriber callbacks and a set of screens, because the pub/sub logic is identical and only the plumbing that owns those collections differs**.

## Before you start

You can already:

- Keep one WebSocket server alive — login, heartbeat, backoff, catch-up by sequence number → [[backend/02-networking-and-protocols/14-real-time-5/index|the main lesson]] builds on [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4]].
- Say what a load balancer in front of several servers does with a new connection → [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2]] helps.
- Read code in at least one language below. Read §1, §2 and your languages.

After this lesson you will be able to:

1. Explain why "loop over my connections and send" breaks the moment a second server exists.
2. Share events between servers with a publish/subscribe bus, and say what Redis and PostgreSQL offer for the real version.
3. Size one server's connection count from per-connection memory and file descriptor limits, and cut slow readers loose before their buffers eat the server.

## Think of it like this

The school has two halls. The kitchen screen is mounted in Hall B; Ada pays at the desk in Hall A. The monitor in Hall A shouts "order 42 paid!", but only Hall A can hear it, so the screen sees nothing. The fix is one shared intercom: every monitor shouts into it, and every hall's speaker repeats whatever comes out to everyone standing in that hall. Publishing is shouting into the intercom; subscribing is wiring a hall's speaker to it; fan-out is one shout reaching every hall at once.

**Where the analogy stops working.** A real intercom does not remember. If Hall B's speaker was unplugged for a second, it missed that message for good — and Redis pub/sub (publish/subscribe) is the same, which is why the sequence-number catch-up from Real-time 4 still matters underneath it: a server that was restarting must be able to ask what it missed. For news that must never be lost at all, systems use a log they can replay — Redis Streams or Kafka — instead of a live-only channel.

## 1. The same bus, different collections

| Language | The bus (stand-in for Redis) | One server's own screens | Slow screen cut when… |
|---|---|---|---|
| TypeScript — Node (main lesson) | `Map<string, Set<handler>>`; `publish` returns the subscriber count | a `Set<Screen>`; `bufferedAmount` per screen | `buffered > maxBuffered`, then the screen is removed and marked closed |
| Python | `dict` of channel to `set` of callables | a `set` of screen objects | `buffered > max_buffered`, removed from the set, `open` set false |
| Go | `map[string][]func(string)` | a `[]*Screen` slice, rebuilt without the slow | `Buffered > maxBuffered`, dropped from the slice, `Open` false |
| Java | `Map<String, List<Consumer<String>>>` | an `ArrayList<Screen>`, removed via iterator | `buffered > maxBuffered`, iterator removes it, `open` false |
| Rust | `HashMap<String, Vec<Rc<dyn Fn(&str)>>>` | `RefCell<Vec<Rc<RefCell<Screen>>>>` — ownership made visible | `buffered > max_buffered`, dropped from the kept vec, `open` false |
| C# | `Dictionary<string, List<Action<string>>>` | a `List<Screen>` | `buffered > maxBuffered`, removed, `open` false |

Three things are the same everywhere, because the scaling problem is fixed. A WebSocket connection stays on the server it first reached — it is naturally sticky, unlike one HTTP request that any server can answer and forget — so each server's screen set only ever holds its own connections, and a publisher on server A reaches a screen on server B only through the shared channel. Every subscriber receives every message on the channel, the publisher's own server included (it subscribed too), which is exactly why each server sends only to *its own* screens on receipt: nobody gets the event twice. And a screen that reads slowly is cut loose past a buffered-bytes limit, because unsent data otherwise piles up in the server's memory — backpressure with somewhere to go, since the cut screen reconnects and catches up by sequence number.

What genuinely changes is the plumbing for callbacks and shared mutation. Python sets and Java or C# lists hold handlers directly; Go slices of function values do the same job. Rust makes the ownership explicit instead: handlers are reference-counted closures in a `Vec`, screens are shared through `Rc<RefCell<...>>`, and a `LiveServer` must be wrapped in `Rc` before its method can be handed to the bus as a callback — the compiler will not let a borrowed server outlive the bus that calls it, which is the same lifetime rule the other languages leave to convention. The JSON (JavaScript Object Notation) message `{"order":42,"status":"paid"}` is built as a fixed-format string in every example here rather than through a JSON library, because the lesson's payload shape is fixed; production code encodes with the language's library and the bus carries the resulting text unchanged.

The real deployment behind the stand-in bus is named in the lesson and worth keeping straight. With Redis, each server uses *two* connections — one subscribed, because a connection that has called `SUBSCRIBE` cannot issue other commands, and a duplicate for publishing — then `PUBLISH orders "..."` on one side and a subscription handler that replays to local screens on the other. PostgreSQL offers the same shape in-process with `LISTEN` and `NOTIFY`, including the useful property that a `NOTIFY` inside a transaction only escapes if the transaction commits. Neither stores messages or promises delivery; both are the live intercom, with Real-time 4's catch-up underneath.

Capacity is arithmetic, identical in every language and worth doing before the load test does it for you. An idle connection costs kernel buffers plus framework objects plus your per-screen state — say 50 KB (kilobyte) as the lesson does, and 50,000 connections need $50{,}000 \times 50\ \text{KB} = 2{,}500{,}000\ \text{KB}$, about 2.5 GB (gigabyte) of RAM (random-access memory) before any useful work. The other ceiling arrives first on many machines: each connection is one file descriptor, the default per-process limit (`ulimit -n`) is often 1024, and connection 1025 fails with the too-many-open-files error until the limit is raised. Broadcasting one event to 50,000 sockets is then 50,000 writes on the event loop — and the load test the lesson lists measures exactly those axes: how many connections, how fast they can arrive, how long fan-out takes to reach the last screen, and whether slow readers stay flat.

## Terms used in this lesson

1. **Pub/sub (publish/subscribe)**: This is a messaging style where senders publish messages to a named channel and every subscriber of that channel receives them, with no sender needing to know who is listening.
2. **Redis**: This is an in-memory data store with pub/sub built in — `PUBLISH orders "..."` to send and `SUBSCRIBE orders` to listen — used here as the shared channel between servers.
3. **`LISTEN` / `NOTIFY`**: These are PostgreSQL's own pub/sub commands, a lighter-weight shared channel when Postgres is already in the system.
4. **Fan-out**: This is one event being delivered to many listeners, here one paid order reaching every kitchen screen on every server.
5. **Sticky session**: This is a load balancer sending all of one client's requests to the same server. A WebSocket is naturally sticky because the connection itself never moves; polling and Server-Sent Events (SSE) fallbacks may need stickiness configured.
6. **Backpressure**: This is what happens when a client reads more slowly than the server sends, so unsent data piles up in the server's memory — the browser exposes it as `bufferedAmount`, Node as `socket.writableLength`.
7. **File descriptor limit**: This is the maximum number of open files and connections one process may hold, shown by `ulimit -n`, and the usual first ceiling on connection count.

## 2. Python

Two small classes carry the whole lesson. `Bus` is a dict from channel name to a set of handler callables; `publish` calls every handler and returns how many there were, the same answer Redis gives. `LiveServer` subscribes its own send method in its constructor when a bus is passed, and calls it directly when one is not — the bug and the fix are the two branches of `order_paid`, side by side, exactly as in the main lesson's `live-server.ts`. A screen is a plain object with a `received` list, a `buffered` byte count and an `open` flag.

Save as `main.py`, run with `python3 main.py`:

```python
class Bus:
    def __init__(self):
        self.channels = {}  # channel -> set of handlers

    def subscribe(self, channel, handler):
        self.channels.setdefault(channel, set()).add(handler)

    def publish(self, channel, message):
        handlers = self.channels.get(channel, set())
        for handler in handlers:
            handler(message)
        return len(handlers)  # Redis also answers with the subscriber count

    def subscriber_count(self, channel):
        return len(self.channels.get(channel, set()))


class Screen:
    def __init__(self, name, buffered=0):
        self.name = name
        self.received = []
        self.buffered = buffered
        self.open = True


class LiveServer:
    def __init__(self, name, bus=None, max_buffered=1_000_000):
        self.name = name
        self.bus = bus
        self.max_buffered = max_buffered
        self.screens = set()
        if bus is not None:
            bus.subscribe("orders", self.send_to_my_screens)

    def connect(self, screen):
        self.screens.add(screen)

    def order_paid(self, order):
        message = '{"order":%d,"status":"paid"}' % order
        if self.bus is not None:
            self.bus.publish("orders", message)  # reaches every server
        else:
            self.send_to_my_screens(message)  # only screens on THIS server

    def send_to_my_screens(self, message):
        for screen in list(self.screens):
            if screen.buffered > self.max_buffered:  # too slow to keep up: cut it loose
                screen.open = False
                self.screens.discard(screen)
                continue
            screen.received.append(message)

    @property
    def connections(self):
        return len(self.screens)


def memory_line(connections, kb_each):
    total_kb = connections * kb_each
    hundredths = total_kb * 100 // 1_000_000  # 1 GB = 1,000,000 KB, as in the lesson
    return f"{hundredths // 100}.{hundredths % 100:02d} GB"


def main():
    # Without a bus: the screen on server B never hears about A's payment.
    a_alone = LiveServer("A")
    b_alone = LiveServer("B")
    kitchen_alone = Screen("kitchen")
    b_alone.connect(kitchen_alone)
    a_alone.order_paid(42)
    assert kitchen_alone.received == [], kitchen_alone.received
    print("without bus: kitchen received nothing")

    # With a shared bus: every server tells its own screens.
    bus = Bus()
    server_a = LiveServer("A", bus)
    server_b = LiveServer("B", bus)
    kitchen = Screen("kitchen")
    counter = Screen("counter")
    server_b.connect(kitchen)
    server_a.connect(counter)
    assert bus.subscriber_count("orders") == 2
    server_a.order_paid(42)
    expected = ['{"order":42,"status":"paid"}']
    assert kitchen.received == expected, kitchen.received
    assert counter.received == expected, counter.received
    print(f"with bus: kitchen received {kitchen.received[0]}")
    print(f"with bus: counter received {counter.received[0]}")
    print(f"subscribers on orders: {bus.subscriber_count('orders')}")

    # A screen that cannot keep up is disconnected; the rest carry on.
    bus2 = Bus()
    busy_a = LiveServer("A", bus2, max_buffered=1000)
    slow = Screen("slow", buffered=5000)
    fast = Screen("fast")
    busy_a.connect(slow)
    busy_a.connect(fast)
    busy_a.order_paid(7)
    assert slow.open is False
    assert len(fast.received) == 1
    assert busy_a.connections == 1
    print("slow screen: disconnected, fast screen received 1")
    print(f"connections on A after cut: {busy_a.connections}")

    print("memory for 20000 connections at 64 KB each: " + memory_line(20000, 64))
    print("ok: broken broadcast fixed by pub/sub")


if __name__ == "__main__":
    main()
```

```text
without bus: kitchen received nothing
with bus: kitchen received {"order":42,"status":"paid"}
with bus: counter received {"order":42,"status":"paid"}
subscribers on orders: 2
slow screen: disconnected, fast screen received 1
connections on A after cut: 1
memory for 20000 connections at 64 KB each: 1.28 GB
ok: broken broadcast fixed by pub/sub
```

**Verified here:** `python3 main.py` — checked with Python 3.14.10. The three scenarios are the main lesson lab's three tests with the same values, including the slow screen at 5000 buffered bytes against a 1000-byte limit.

## 3. Go

Function values are first-class but not comparable, so the bus keeps handlers in a slice per channel rather than a set — order of delivery is subscription order, which changes nothing observable here. A `LiveServer` subscribes a method value on its bus in the constructor, and `sendToMyScreens` rebuilds the screen slice without any screen it cuts, which is the Go spelling of removing from a set while iterating. The two `nil` cases do the lesson's branching: a nil bus means the broken broadcast, a nil channel entry means no subscribers.

Save as `main.go`, run with `go run main.go`:

```go
package main

import (
	"fmt"
	"log"
)

type Bus struct {
	channels map[string][]func(string)
}

func NewBus() *Bus {
	return &Bus{channels: make(map[string][]func(string))}
}

func (b *Bus) Subscribe(channel string, handler func(string)) {
	b.channels[channel] = append(b.channels[channel], handler)
}

func (b *Bus) Publish(channel string, message string) int {
	handlers := b.channels[channel]
	for _, handler := range handlers {
		handler(message)
	}
	return len(handlers) // Redis also answers with the subscriber count
}

func (b *Bus) SubscriberCount(channel string) int {
	return len(b.channels[channel])
}

type Screen struct {
	Name     string
	Received []string
	Buffered int
	Open     bool
}

func NewScreen(name string, buffered int) *Screen {
	return &Screen{Name: name, Buffered: buffered, Open: true}
}

type LiveServer struct {
	Name        string
	screens     []*Screen
	bus         *Bus
	maxBuffered int
}

func NewLiveServer(name string, bus *Bus, maxBuffered int) *LiveServer {
	server := &LiveServer{Name: name, bus: bus, maxBuffered: maxBuffered}
	if bus != nil {
		bus.Subscribe("orders", server.sendToMyScreens)
	}
	return server
}

func (s *LiveServer) Connect(screen *Screen) {
	s.screens = append(s.screens, screen)
}

func (s *LiveServer) OrderPaid(order int) {
	message := fmt.Sprintf("{\"order\":%d,\"status\":\"paid\"}", order)
	if s.bus != nil {
		s.bus.Publish("orders", message) // reaches every server
	} else {
		s.sendToMyScreens(message) // only screens on THIS server
	}
}

func (s *LiveServer) sendToMyScreens(message string) {
	kept := s.screens[:0]
	for _, screen := range s.screens {
		if screen.Buffered > s.maxBuffered { // too slow to keep up: cut it loose
			screen.Open = false
			continue
		}
		screen.Received = append(screen.Received, message)
		kept = append(kept, screen)
	}
	s.screens = kept
}

func (s *LiveServer) Connections() int {
	return len(s.screens)
}

func main() {
	// Without a bus: the screen on server B never hears about A's payment.
	aAlone := NewLiveServer("A", nil, 1_000_000)
	bAlone := NewLiveServer("B", nil, 1_000_000)
	kitchenAlone := NewScreen("kitchen", 0)
	bAlone.Connect(kitchenAlone)
	aAlone.OrderPaid(42)
	if len(kitchenAlone.Received) != 0 {
		log.Fatalf("kitchen received %v without a bus", kitchenAlone.Received)
	}
	fmt.Println("without bus: kitchen received nothing")

	// With a shared bus: every server tells its own screens.
	bus := NewBus()
	serverA := NewLiveServer("A", bus, 1_000_000)
	serverB := NewLiveServer("B", bus, 1_000_000)
	kitchen := NewScreen("kitchen", 0)
	counter := NewScreen("counter", 0)
	serverB.Connect(kitchen)
	serverA.Connect(counter)
	if bus.SubscriberCount("orders") != 2 {
		log.Fatalf("subscribers = %d, want 2", bus.SubscriberCount("orders"))
	}
	serverA.OrderPaid(42)
	expected := "{\"order\":42,\"status\":\"paid\"}"
	if len(kitchen.Received) != 1 || kitchen.Received[0] != expected {
		log.Fatalf("kitchen received %v", kitchen.Received)
	}
	if len(counter.Received) != 1 || counter.Received[0] != expected {
		log.Fatalf("counter received %v", counter.Received)
	}
	fmt.Printf("with bus: kitchen received %s\n", kitchen.Received[0])
	fmt.Printf("with bus: counter received %s\n", counter.Received[0])
	fmt.Printf("subscribers on orders: %d\n", bus.SubscriberCount("orders"))

	// A screen that cannot keep up is disconnected; the rest carry on.
	bus2 := NewBus()
	busyA := NewLiveServer("A", bus2, 1000)
	slow := NewScreen("slow", 5000)
	fast := NewScreen("fast", 0)
	busyA.Connect(slow)
	busyA.Connect(fast)
	busyA.OrderPaid(7)
	if slow.Open {
		log.Fatal("slow screen should be disconnected")
	}
	if len(fast.Received) != 1 {
		log.Fatalf("fast received %v", fast.Received)
	}
	if busyA.Connections() != 1 {
		log.Fatalf("connections = %d, want 1", busyA.Connections())
	}
	fmt.Println("slow screen: disconnected, fast screen received 1")
	fmt.Printf("connections on A after cut: %d\n", busyA.Connections())

	// 20,000 connections at 64 KB each: the lesson's capacity arithmetic.
	totalKB := 20000 * 64
	hundredths := totalKB * 100 / 1_000_000
	fmt.Printf("memory for 20000 connections at 64 KB each: %d.%02d GB\n", hundredths/100, hundredths%100)
	fmt.Println("ok: broken broadcast fixed by pub/sub")
}
```

```text
without bus: kitchen received nothing
with bus: kitchen received {"order":42,"status":"paid"}
with bus: counter received {"order":42,"status":"paid"}
subscribers on orders: 2
slow screen: disconnected, fast screen received 1
connections on A after cut: 1
memory for 20000 connections at 64 KB each: 1.28 GB
ok: broken broadcast fixed by pub/sub
```

**Verified here:** `go run main.go` — checked with Go 1.26.10. `kept := s.screens[:0]` filters the slice in place, reusing its backing array; it writes only slots already read, so no screen is skipped or duplicated while the cut is happening.

## 4. Java

`Consumer<String>` is Java's handler type, and the bus is a `Map` from channel to `List<Consumer<String>>`. `LiveServer` subscribes a method reference (`this::sendToMyScreens`) when the constructor is given a bus, the no-bus constructor passes `null` and takes the broken branch, and the slow-screen cut uses an explicit `Iterator` so removal during the loop is the supported kind. Screens are a small mutable class; in a real server each screen would wrap a socket writer and the `buffered` count would come from the framework's send queue, here it is a field the test sets.

Save as `LiveBus.java`, run with `javac LiveBus.java && java LiveBus`:

```java
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

public final class LiveBus {
    static final class Bus {
        private final Map<String, List<Consumer<String>>> channels = new HashMap<>();

        void subscribe(String channel, Consumer<String> handler) {
            channels.computeIfAbsent(channel, c -> new ArrayList<>()).add(handler);
        }

        int publish(String channel, String message) {
            List<Consumer<String>> handlers = channels.getOrDefault(channel, List.of());
            for (Consumer<String> handler : handlers) {
                handler.accept(message);
            }
            return handlers.size(); // Redis also answers with the subscriber count
        }

        int subscriberCount(String channel) {
            return channels.getOrDefault(channel, List.of()).size();
        }
    }

    static final class Screen {
        final String name;
        final List<String> received = new ArrayList<>();
        int buffered;
        boolean open = true;

        Screen(String name, int buffered) {
            this.name = name;
            this.buffered = buffered;
        }
    }

    static final class LiveServer {
        private final String name;
        private final List<Screen> screens = new ArrayList<>();
        private final Bus bus;
        private final int maxBuffered;

        LiveServer(String name, Bus bus, int maxBuffered) {
            this.name = name;
            this.bus = bus;
            this.maxBuffered = maxBuffered;
            if (bus != null) {
                bus.subscribe("orders", this::sendToMyScreens);
            }
        }

        void connect(Screen screen) {
            screens.add(screen);
        }

        void orderPaid(int order) {
            String message = "{\"order\":" + order + ",\"status\":\"paid\"}";
            if (bus != null) {
                bus.publish("orders", message); // reaches every server
            } else {
                sendToMyScreens(message); // only screens on THIS server
            }
        }

        void sendToMyScreens(String message) {
            Iterator<Screen> it = screens.iterator();
            while (it.hasNext()) {
                Screen screen = it.next();
                if (screen.buffered > maxBuffered) { // too slow to keep up: cut it loose
                    screen.open = false;
                    it.remove();
                    continue;
                }
                screen.received.add(message);
            }
        }

        int connections() {
            return screens.size();
        }
    }

    public static void main(String[] args) {
        // Without a bus: the screen on server B never hears about A's payment.
        LiveServer aAlone = new LiveServer("A", null, 1_000_000);
        LiveServer bAlone = new LiveServer("B", null, 1_000_000);
        Screen kitchenAlone = new Screen("kitchen", 0);
        bAlone.connect(kitchenAlone);
        aAlone.orderPaid(42);
        if (!kitchenAlone.received.isEmpty()) {
            throw new AssertionError(kitchenAlone.received);
        }
        System.out.println("without bus: kitchen received nothing");

        // With a shared bus: every server tells its own screens.
        Bus bus = new Bus();
        LiveServer serverA = new LiveServer("A", bus, 1_000_000);
        LiveServer serverB = new LiveServer("B", bus, 1_000_000);
        Screen kitchen = new Screen("kitchen", 0);
        Screen counter = new Screen("counter", 0);
        serverB.connect(kitchen);
        serverA.connect(counter);
        if (bus.subscriberCount("orders") != 2) {
            throw new AssertionError(bus.subscriberCount("orders"));
        }
        serverA.orderPaid(42);
        String expected = "{\"order\":42,\"status\":\"paid\"}";
        if (!kitchen.received.equals(List.of(expected))) {
            throw new AssertionError(kitchen.received);
        }
        if (!counter.received.equals(List.of(expected))) {
            throw new AssertionError(counter.received);
        }
        System.out.println("with bus: kitchen received " + kitchen.received.get(0));
        System.out.println("with bus: counter received " + counter.received.get(0));
        System.out.println("subscribers on orders: " + bus.subscriberCount("orders"));

        // A screen that cannot keep up is disconnected; the rest carry on.
        Bus bus2 = new Bus();
        LiveServer busyA = new LiveServer("A", bus2, 1000);
        Screen slow = new Screen("slow", 5000);
        Screen fast = new Screen("fast", 0);
        busyA.connect(slow);
        busyA.connect(fast);
        busyA.orderPaid(7);
        if (slow.open) {
            throw new AssertionError("slow screen should be disconnected");
        }
        if (fast.received.size() != 1) {
            throw new AssertionError(fast.received);
        }
        if (busyA.connections() != 1) {
            throw new AssertionError(busyA.connections());
        }
        System.out.println("slow screen: disconnected, fast screen received 1");
        System.out.println("connections on A after cut: " + busyA.connections());

        // 20,000 connections at 64 KB each: the lesson's capacity arithmetic.
        int totalKb = 20000 * 64;
        int hundredths = totalKb * 100 / 1_000_000;
        System.out.printf("memory for 20000 connections at 64 KB each: %d.%02d GB%n",
                hundredths / 100, hundredths % 100);
        System.out.println("ok: broken broadcast fixed by pub/sub");
    }
}
```

```text
without bus: kitchen received nothing
with bus: kitchen received {"order":42,"status":"paid"}
with bus: counter received {"order":42,"status":"paid"}
subscribers on orders: 2
slow screen: disconnected, fast screen received 1
connections on A after cut: 1
memory for 20000 connections at 64 KB each: 1.28 GB
ok: broken broadcast fixed by pub/sub
```

**Verified here:** `javac LiveBus.java && java LiveBus` — checked with Java 21.0.13. `computeIfAbsent` is the idiomatic get-or-create for the channel list; removing through the iterator is the one supported way to cut a screen mid-broadcast without skipping the next one.

## 5. Rust

Rust makes the lifetime plumbing visible, which is the honest cost of the same design. The bus holds reference-counted closures (`Rc<dyn Fn(&str)>`) keyed by channel; a `LiveServer`'s screen list lives behind a `RefCell` because the bus handler needs to send to it through a shared reference; and each screen is an `Rc<RefCell<Screen>>` so the test can inspect the same screen the server mutated. A server must be wrapped in `Rc` before its `send_to_my_screens` can be handed to the bus as a closure — the borrow checker refuses a handler that borrows a server which might be dropped first, the exact rule other languages enforce by convention. No crate is involved; this is all standard-library ownership machinery.

Save as `main.rs`, run with `rustc main.rs -o main && ./main`:

```rust
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

struct Bus {
    channels: HashMap<String, Vec<Rc<dyn Fn(&str)>>>,
}

impl Bus {
    fn new() -> Self {
        Bus {
            channels: HashMap::new(),
        }
    }

    fn subscribe(&mut self, channel: &str, handler: Rc<dyn Fn(&str)>) {
        self.channels
            .entry(channel.to_string())
            .or_default()
            .push(handler);
    }

    fn publish(&self, channel: &str, message: &str) -> usize {
        let empty: Vec<Rc<dyn Fn(&str)>> = Vec::new();
        let handlers = self.channels.get(channel).unwrap_or(&empty);
        for handler in handlers {
            handler(message);
        }
        handlers.len() // Redis also answers with the subscriber count
    }

    fn subscriber_count(&self, channel: &str) -> usize {
        self.channels.get(channel).map(|h| h.len()).unwrap_or(0)
    }
}

struct Screen {
    name: String,
    received: Vec<String>,
    buffered: usize,
    open: bool,
}

fn new_screen(name: &str, buffered: usize) -> Rc<RefCell<Screen>> {
    Rc::new(RefCell::new(Screen {
        name: name.to_string(),
        received: Vec::new(),
        buffered,
        open: true,
    }))
}

struct LiveServer {
    name: String,
    screens: RefCell<Vec<Rc<RefCell<Screen>>>>,
    max_buffered: usize,
}

impl LiveServer {
    fn new(name: &str, max_buffered: usize) -> Self {
        LiveServer {
            name: name.to_string(),
            screens: RefCell::new(Vec::new()),
            max_buffered,
        }
    }

    fn connect(&self, screen: &Rc<RefCell<Screen>>) {
        self.screens.borrow_mut().push(screen.clone());
    }

    fn connections(&self) -> usize {
        self.screens.borrow().len()
    }

    fn order_paid(&self, order: u32, bus: Option<&Bus>) {
        let message = format!("{{\"order\":{order},\"status\":\"paid\"}}");
        match bus {
            Some(bus) => {
                bus.publish("orders", &message); // reaches every server
            }
            None => self.send_to_my_screens(&message), // only screens on THIS server
        }
    }

    fn send_to_my_screens(&self, message: &str) {
        // Snapshot the Rc handles first, so no borrow of the screen
        // list is live while those same screens are mutated below.
        let screens = self.screens.borrow().clone();
        let mut kept = Vec::new();
        for screen in screens {
            let cut = {
                let mut screen = screen.borrow_mut();
                if screen.buffered > self.max_buffered {
                    // too slow to keep up: cut it loose
                    screen.open = false;
                    true
                } else {
                    screen.received.push(message.to_string());
                    false
                }
            };
            if !cut {
                kept.push(screen);
            }
        }
        *self.screens.borrow_mut() = kept;
    }
}

fn main() {
    // Without a bus: the screen on server B never hears about A's payment.
    let a_alone = LiveServer::new("A", 1_000_000);
    let b_alone = LiveServer::new("B", 1_000_000);
    let kitchen_alone = new_screen("kitchen", 0);
    b_alone.connect(&kitchen_alone);
    a_alone.order_paid(42, None);
    assert_eq!(kitchen_alone.borrow().name, "kitchen");
    assert!(kitchen_alone.borrow().received.is_empty());
    println!("without bus: kitchen received nothing");

    // With a shared bus: every server tells its own screens. Each
    // server is Rc-wrapped so its send method can live in the bus
    // as a closure that outlives this stack frame's plain variables.
    let mut bus = Bus::new();
    let server_a = Rc::new(LiveServer::new("A", 1_000_000));
    let server_b = Rc::new(LiveServer::new("B", 1_000_000));
    bus.subscribe(
        "orders",
        Rc::new({
            let a = server_a.clone();
            move |m: &str| a.send_to_my_screens(m)
        }),
    );
    bus.subscribe(
        "orders",
        Rc::new({
            let b = server_b.clone();
            move |m: &str| b.send_to_my_screens(m)
        }),
    );
    let kitchen = new_screen("kitchen", 0);
    let counter = new_screen("counter", 0);
    server_b.connect(&kitchen);
    server_a.connect(&counter);
    assert_eq!(bus.subscriber_count("orders"), 2);
    server_a.order_paid(42, Some(&bus));
    let expected = "{\"order\":42,\"status\":\"paid\"}".to_string();
    assert_eq!(kitchen.borrow().received, vec![expected.clone()]);
    assert_eq!(counter.borrow().received, vec![expected]);
    println!("with bus: kitchen received {}", kitchen.borrow().received[0]);
    println!("with bus: counter received {}", counter.borrow().received[0]);
    println!("subscribers on orders: {}", bus.subscriber_count("orders"));

    // A screen that cannot keep up is disconnected; the rest carry on.
    let mut bus2 = Bus::new();
    let busy_a = Rc::new(LiveServer::new("A", 1000));
    bus2.subscribe(
        "orders",
        Rc::new({
            let a = busy_a.clone();
            move |m: &str| a.send_to_my_screens(m)
        }),
    );
    let slow = new_screen("slow", 5000);
    let fast = new_screen("fast", 0);
    busy_a.connect(&slow);
    busy_a.connect(&fast);
    busy_a.order_paid(7, Some(&bus2));
    assert!(!slow.borrow().open);
    assert_eq!(fast.borrow().received.len(), 1);
    assert_eq!(busy_a.connections(), 1);
    println!("slow screen: disconnected, fast screen received 1");
    println!("connections on A after cut: {}", busy_a.connections());

    // 20,000 connections at 64 KB each: the lesson's capacity arithmetic.
    let total_kb = 20000 * 64;
    let hundredths = total_kb * 100 / 1_000_000;
    println!(
        "memory for 20000 connections at 64 KB each: {}.{:02} GB",
        hundredths / 100,
        hundredths % 100
    );
    println!("ok: broken broadcast fixed by pub/sub");
}
```

```text
without bus: kitchen received nothing
with bus: kitchen received {"order":42,"status":"paid"}
with bus: counter received {"order":42,"status":"paid"}
subscribers on orders: 2
slow screen: disconnected, fast screen received 1
connections on A after cut: 1
memory for 20000 connections at 64 KB each: 1.28 GB
ok: broken broadcast fixed by pub/sub
```

**Verified here:** `rustc main.rs -o main && ./main` — checked with Rust 1.96.0.

## 6. C#

`Action<string>` is the handler type, `Dictionary<string, List<Action<string>>>` is the bus, and a constructor that takes an optional `Bus` reproduces the lesson's two branches exactly: subscribe `SendToMyScreens` as a method group when a bus arrives, fall back to calling it directly when the parameter is `null`. Removing a slow screen mid-loop uses a reverse-index loop or a `kept` list — here a filtered rebuild, the same shape as Go. In a real ASP.NET Core server each screen would wrap a `System.Net.WebSockets.WebSocket` and the buffered count would be approximated from outstanding sends.

Save as `Program.cs` (any modern .NET project: `dotnet new console`, replace its `Program.cs`, then `dotnet run`):

```csharp
using System;
using System.Collections.Generic;

static class Program
{
    sealed class Bus
    {
        readonly Dictionary<string, List<Action<string>>> channels = new();

        public void Subscribe(string channel, Action<string> handler)
        {
            if (!channels.TryGetValue(channel, out var handlers))
            {
                handlers = new List<Action<string>>();
                channels[channel] = handlers;
            }
            handlers.Add(handler);
        }

        public int Publish(string channel, string message)
        {
            if (!channels.TryGetValue(channel, out var handlers)) return 0;
            foreach (var handler in handlers) handler(message);
            return handlers.Count; // Redis also answers with the subscriber count
        }

        public int SubscriberCount(string channel)
        {
            return channels.TryGetValue(channel, out var handlers) ? handlers.Count : 0;
        }
    }

    sealed class Screen
    {
        public string Name;
        public readonly List<string> Received = new();
        public int Buffered;
        public bool Open = true;

        public Screen(string name, int buffered)
        {
            Name = name;
            Buffered = buffered;
        }
    }

    sealed class LiveServer
    {
        readonly string name;
        readonly List<Screen> screens = new();
        readonly Bus bus;
        readonly int maxBuffered;

        public LiveServer(string name, Bus bus, int maxBuffered = 1_000_000)
        {
            this.name = name;
            this.bus = bus;
            this.maxBuffered = maxBuffered;
            bus?.Subscribe("orders", SendToMyScreens);
        }

        public void Connect(Screen screen) => screens.Add(screen);

        public void OrderPaid(int order)
        {
            string message = $"{{\"order\":{order},\"status\":\"paid\"}}";
            if (bus != null) bus.Publish("orders", message); // reaches every server
            else SendToMyScreens(message); // only screens on THIS server
        }

        void SendToMyScreens(string message)
        {
            var kept = new List<Screen>();
            foreach (var screen in screens)
            {
                if (screen.Buffered > maxBuffered) // too slow to keep up: cut it loose
                {
                    screen.Open = false;
                    continue;
                }
                screen.Received.Add(message);
                kept.Add(screen);
            }
            screens.Clear();
            screens.AddRange(kept);
        }

        public int Connections => screens.Count;
    }

    static void Main()
    {
        // Without a bus: the screen on server B never hears about A's payment.
        var aAlone = new LiveServer("A", null);
        var bAlone = new LiveServer("B", null);
        var kitchenAlone = new Screen("kitchen", 0);
        bAlone.Connect(kitchenAlone);
        aAlone.OrderPaid(42);
        if (kitchenAlone.Received.Count != 0)
            throw new Exception($"kitchen received {kitchenAlone.Received.Count} without a bus");
        Console.WriteLine("without bus: kitchen received nothing");

        // With a shared bus: every server tells its own screens.
        var bus = new Bus();
        var serverA = new LiveServer("A", bus);
        var serverB = new LiveServer("B", bus);
        var kitchen = new Screen("kitchen", 0);
        var counter = new Screen("counter", 0);
        serverB.Connect(kitchen);
        serverA.Connect(counter);
        if (bus.SubscriberCount("orders") != 2)
            throw new Exception($"subscribers = {bus.SubscriberCount("orders")}, want 2");
        serverA.OrderPaid(42);
        string expected = "{\"order\":42,\"status\":\"paid\"}";
        if (kitchen.Received.Count != 1 || kitchen.Received[0] != expected)
            throw new Exception("kitchen mismatch");
        if (counter.Received.Count != 1 || counter.Received[0] != expected)
            throw new Exception("counter mismatch");
        Console.WriteLine($"with bus: kitchen received {kitchen.Received[0]}");
        Console.WriteLine($"with bus: counter received {counter.Received[0]}");
        Console.WriteLine($"subscribers on orders: {bus.SubscriberCount("orders")}");

        // A screen that cannot keep up is disconnected; the rest carry on.
        var bus2 = new Bus();
        var busyA = new LiveServer("A", bus2, 1000);
        var slow = new Screen("slow", 5000);
        var fast = new Screen("fast", 0);
        busyA.Connect(slow);
        busyA.Connect(fast);
        busyA.OrderPaid(7);
        if (slow.Open) throw new Exception("slow screen should be disconnected");
        if (fast.Received.Count != 1) throw new Exception("fast mismatch");
        if (busyA.Connections != 1) throw new Exception($"connections = {busyA.Connections}, want 1");
        Console.WriteLine("slow screen: disconnected, fast screen received 1");
        Console.WriteLine($"connections on A after cut: {busyA.Connections}");

        // 20,000 connections at 64 KB each: the lesson's capacity arithmetic.
        int totalKb = 20000 * 64;
        int hundredths = totalKb * 100 / 1_000_000;
        Console.WriteLine($"memory for 20000 connections at 64 KB each: {hundredths / 100}.{hundredths % 100:00} GB");
        Console.WriteLine("ok: broken broadcast fixed by pub/sub");
    }
}
```

```text
without bus: kitchen received nothing
with bus: kitchen received {"order":42,"status":"paid"}
with bus: counter received {"order":42,"status":"paid"}
subscribers on orders: 2
slow screen: disconnected, fast screen received 1
connections on A after cut: 1
memory for 20000 connections at 64 KB each: 1.28 GB
ok: broken broadcast fixed by pub/sub
```

**Not run here:** no .NET SDK is installed on the machine this companion was checked on (`dotnet` is not found), so this example is shown unrun and the block above is its expected output, not a captured one. Its Python, Go, Java and Rust twins above produce exactly those eight lines.

## Why there is no C section

The mechanism of this lesson is a shared channel between servers, and the lab demonstrates it with in-process bus and server objects — no socket is opened anywhere in it. A C version would hand-build the channel table, the handler lists and the screen set, and then still need a Redis client library to do anything real, since ISO C ships no networking broker client and no pub/sub. That is a linked-lists lesson wearing a scaling costume; the capacity arithmetic (per-connection memory, file descriptor limits) is operating-system accounting shown in §1, not a C idiom. C is left out deliberately — contrast Real-time 3 in Other Languages, where C is included because frame bytes on a socket are the lesson itself.

## Check your understanding

1. Each connection uses 64 KB on your server. How many gigabytes do 20,000 connections need, taking 1 GB as 1,000,000 KB?
2. You run three servers, each subscribed once to the channel `orders`. One server publishes. How many servers receive it, and why does nobody's screen get the event twice?
3. A server holds 1,000 connections fine, and connection 1,025 fails with the too-many-open-files error. What do you check first?
4. Redis pub/sub does not ___ messages, so a restarting server misses them. For events that must never be lost, what do you use instead, so a consumer can ___ from where it stopped?
5. One tablet on very slow Wi-Fi is subscribed to a busy feed. Why can it hurt the whole server, and what should the server do about it?

<details>
<summary>Answers — after your attempt</summary>

1. 1.28 GB: $20{,}000 \times 64\ \text{KB} = 1{,}280{,}000\ \text{KB}$, and 1,280,000 KB at 1,000,000 KB per gigabyte is 1.28 gigabytes — before any useful work, and under the lesson's assumed per-connection cost, which you should measure on your own server.
2. All 3, the publisher included, because every server subscribed — including the one that published. Each server then sends only to its own screens, so each screen receives the event exactly once.
3. The process's file descriptor limit (`ulimit -n`). Every connection is one descriptor, the common default is 1024, and the 1025th connection failing is that ceiling announcing itself — raise the limit, then re-measure memory.
4. Store, then replay. A log such as Redis Streams or Kafka keeps messages so a consumer can read from where it stopped; live-only pub/sub is for news a catch-up or a snapshot can safely replace.
5. Messages it cannot yet receive pile up in its send buffer, in server memory, growing for as long as the feed stays busy — enough slow clients exhaust memory for everyone. Watch each socket's buffered amount and, past a limit, drop or disconnect that screen; it reconnects and catches up from its sequence numbers while the fast screens carry on.

</details>

## Practice — independent task

**In the language you'd most like to use after TypeScript:** rebuild the bus and two servers from memory — a screen on server B, an order paid on server A — first with no bus, then with a shared one, then add a slow screen over a small buffer limit and watch it being cut while a fast screen on the same server carries on.

**Done when:** your no-bus run leaves the kitchen screen with exactly nothing, your bus run delivers `{"order":42,"status":"paid"}` to both a screen on the publishing server and one on the other, your subscriber count reads 2, your slow screen ends up disconnected with the fast one still receiving, and you can do the 20,000-connection memory sum for a per-connection cost you measured yourself.

## Before moving on

You can explain the broken broadcast, fix it with a shared channel, and size the machine underneath it — and that closes the real-time sequence and section 02 itself.

**Recap.** A WebSocket stays on the server it reached, so news must travel between servers: publish once to a shared channel (Redis `PUBLISH`/`SUBSCRIBE`, or PostgreSQL `LISTEN`/`NOTIFY`), let every server replay it to its own screens, and never store-and-pray on a live-only channel — sequence catch-up or a replayable log covers the gaps. Capacity is per-connection memory times connections, capped first by file descriptors, and backpressure is handled per screen: past a buffered-bytes limit, cut the slow reader loose and let it catch up. That is the whole scaling story: sticky connections, shared news, honest limits.

**Next.** Onward out of this section, exactly where the main lesson sends you: [[backend/03-api-engineering/index|API Engineering]] — now that you know how requests travel, how to design them so they can change, be paged through, be limited and be safely retried. There is no lesson after Real-time 5 in section 02; this companion is the last of the section.

## Related

- [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5]] — the main lesson
- [[backend/02-networking-and-protocols/13-real-time-4/in-other-languages|Real-time 4 in Other Languages]] — the catch-up these servers rely on when a channel message is missed
- [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Express: Real-time Updates]] — the Mama Put kitchen screen with Redis pub/sub
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]] — testing all of this under load
