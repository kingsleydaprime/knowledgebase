---
id: 59f89766-66ec-4325-8446-16a497904ceb
---

# Classes and the Object Model

**A Python class opts into the language's syntax by defining dunder methods — agreed method names — instead of declaring an interface.**

## Before you start
<!-- bite: 11bf2e23-99f1-4e2f-be99-a2af9a577dbf -->

You should have [[programming-fundamentals/13-objects-and-classes|objects and classes]] as concepts, [[languages/06-python/02-the-data-model|02 — The Data Model]] for "everything is an object" and "assignment binds names", and [[languages/06-python/04-functions-and-scope|04 — Functions and Scope]] for functions as values with parameters — `self` will turn out to be an ordinary one.

After this lesson you will be able to:

1. Write a class with class attributes, instance attributes, `__init__`, a classmethod and a staticmethod, and say who shares what.
2. Implement `__repr__`, `__str__`, `__eq__`, `__hash__`, `__lt__` and `__add__` so `len`, addition, sorting and set membership work on your objects.
3. Replace getters and setters with a property, and boilerplate data classes with a dataclass.
4. Compute a method resolution order by hand, and say what `super()` actually calls in multiple inheritance.

## What classes and the object model are
<!-- bite: a5b90c4f-10e8-4fb7-81c3-58d58c65866d -->

Python has classes, inheritance and polymorphism → [[programming-fundamentals/13-objects-and-classes|objects and classes]]. What makes it different from Java or C# is that **behaviour is opted into by implementing methods with specific names, not by declaring that you implement an interface.** Write `__len__` and `len(x)` works; write `__add__` and `a + b` works; write `__iter__` and `for` works — no registration step in between, and no base class owed to anyone.

## Think of it like this
<!-- bite: d244c8f5-45d9-4326-bc49-be09917cf4c5 -->

Think of players in a party game who earn powers by holding up the right card. Show the steering-wheel card and your piece can be driven; show the coin card and it can collect. Nobody checks a roster — the card in your hand is the whole credential.

**Where the analogy stops working.** There are no physical cards and no game master collecting them: Python simply looks for a method with the agreed name when an operation runs, and raises `TypeError` at that moment if it is missing. Opting in is nothing more — or less — than naming a method correctly.

## Where we stopped
<!-- bite: c31e2f97-6161-4313-9807-6ee2ad5ec03f -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/04-functions-and-scope|lesson 04]]: environment, data-model experiments, the collections lab, and `scope_lab.py` functions. The functions are good tools but nothing yet holds state with behaviour attached. This lesson adds `account.py` experiments: an account with a shared rate, a money type built from protocols, a validated circle, and a dataclass point.

## Terms used in this lesson
<!-- bite: 4c2c5861-c3e6-43e1-9137-988d6536bb94 -->

1. **Class attribute and instance attribute**: A class attribute belongs to the class and is shared by every instance. An instance attribute belongs to one object, set on `self` in `__init__`.
2. **`self` and `cls`**: `self` is the instance an instance method operates on, passed in by the interpreter. `cls` is the class itself, passed to a classmethod.
3. **Dunder method**: A method wrapped in double underscores (`__len__`, `__add__`) that hooks the class into a piece of language syntax — a protocol.
4. **Property**: A computed attribute accessed like a plain field. The getter, setter and read-only forms let validation arrive later without changing callers.
5. **Dataclass**: A decorator-generated data holder (`@dataclass`) supplying `__init__`, `__repr__` and `__eq__`; `frozen`, `slots` and `kw_only` tune it.
6. **Method resolution order (MRO) and `super()`**: The MRO is the exact class order attribute lookup follows. `super()` means "the next class in the MRO", which is not always a parent.
7. **Composition**: Building a class from objects of other classes it *has*, instead of extending a class it *is*. The preferred default.

## Step 1: The basics — Account, self, and the shared-attribute trap
<!-- bite: ba207d71-2d5b-4f7f-8394-ca6994b4e2fc -->

```python
class Account:
    interest_rate = 0.02              # CLASS attribute — shared by all instances

    def __init__(self, owner, balance=0):
        self.owner = owner            # INSTANCE attributes
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount

    @classmethod
    def from_dict(cls, data):         # alternative constructor
        return cls(data["owner"], data["balance"])

    @staticmethod
    def validate(amount):             # namespaced function; no self/cls
        return amount > 0
```

**`self` is an ordinary parameter**, explicitly declared and explicitly passed by the interpreter. `account.deposit(50)` is sugar for `Account.deposit(account, 50)`. The explicitness is deliberate — *explicit is better than implicit*.

## Step 1: The basics: the shared-attribute trap
<!-- bite: 04a7ecd1-e1eb-44f1-8b07-524b6768e415 -->

**The class-attribute trap**, which is the same mutable-default bug wearing a different hat:

```python
class Basket:
    items = []              # ✗ SHARED by every instance

    def add(self, item):
        self.items.append(item)     # mutates the class attribute
```

Put mutable state in `__init__`, always.

**Done when** you can say which attributes two `Account` objects share, and what `Account.deposit(account, 50)` proves about `self`.

## Step 2: Dunder methods — the protocols
<!-- bite: 814be0bd-ee63-47b4-8661-6644963bd443 -->

Double-underscore methods hook your class into the language's syntax. **This is the core of Python's object model**: `len(x)` calls `x.__len__()`, `a + b` calls `a.__add__(b)`, `for i in x` calls `x.__iter__()`. Fragment — the `...` bodies stand for implementations worked example 2 writes out in full for the money case:

```python
class Money:
    def __init__(self, pence): self.pence = pence

    def __repr__(self):  return f"Money({self.pence})"      # for developers
    def __str__(self):   return f"£{self.pence / 100:.2f}"  # for users
    def __eq__(self, other): return self.pence == other.pence
    def __hash__(self):  return hash(self.pence)            # needed if __eq__ defined
    def __lt__(self, other): return self.pence < other.pence
    def __add__(self, other): return Money(self.pence + other.pence)
    def __len__(self): ...
    def __getitem__(self, key): ...        # enables x[key] AND iteration
    def __contains__(self, item): ...      # enables `in`
    def __call__(self, *args): ...         # makes the instance callable
```

**Always define `__repr__`.** It's what you see in the REPL, in a debugger, in a list, and in a log line. The default (`<__main__.Money object at 0x...>`) tells you nothing when you most need information.

## Step 2: Dunder methods: equality, hashing and duck typing
<!-- bite: a6c15950-b957-47ba-9573-9c0ab4357bc5 -->

**If you define `__eq__`, define `__hash__`** — otherwise Python sets `__hash__` to `None` and your objects can't go in sets or dict keys. Equal objects must hash equally.

**The consequence of protocols over declarations:** anything with `__iter__` is iterable, anything with `__len__` works with `len()`, and no base class or interface declaration is involved. This is **duck typing** with hooks, and it's why `collections.abc` types work with your classes without your classes knowing they exist.

**Done when** you can match each of `len(x)`, `a + b`, `for i in x` and `x[key]` to the dunder Python calls, and say why `__eq__` drags `__hash__` behind it.

## Step 3: Properties — validation without getters
<!-- bite: 21dd7cc8-44e0-4cef-bd14-c1d13d7af0d7 -->

Properties are computed attributes that look like plain ones:

```python
class Circle:
    def __init__(self, radius): self._radius = radius

    @property
    def radius(self): return self._radius

    @radius.setter
    def radius(self, value):
        if value <= 0: raise ValueError("radius must be positive")
        self._radius = value

    @property
    def area(self): return 3.14159 * self._radius ** 2      # read-only
```

## Step 3: Properties: using one
<!-- bite: 95db985f-a521-4a1f-bb4a-7823a89d4d47 -->

Fragment — `c` stands for a `Circle` instance; the two lines are the whole interface your callers ever see:

```python
c.radius = 5      # runs the setter, validates
c.area            # computed; no parentheses
```

**This is why Python code doesn't have getters and setters everywhere.** In Java you write them upfront because turning a public field into a method later breaks callers. In Python you expose the attribute directly and *convert it to a property later if you ever need to* — the call sites don't change. Writing `get_radius()` in Python is importing a solution to a problem the language doesn't have.

**Done when** you can explain what runs on `c.radius = 5` and on a bare `c.area`, and why no call site moved.

## Step 4: Privacy by convention
<!-- bite: 5f0ec5b4-fc20-4a8d-bbf6-cb5e86c005c2 -->

- `name` — public
- `_name` — internal. **Convention only**; nothing stops you, but you're on your own
- `__name` — name-mangled to `_ClassName__name`. Not privacy; it exists to stop subclasses *accidentally* colliding

Python's position is *we're all consenting adults here*. It trades enforcement for the ability to inspect and monkey-patch anything, which is why testing and debugging tools in Python can do things they can't elsewhere.

**Done when** you can name what `_radius` relies on (agreement, not enforcement) and what double-underscore prefixing actually prevents.

## Step 5: Dataclasses — the data-holder done for you
<!-- bite: 43dbb16e-ca67-4391-8fe2-49d3dd8aadd4 -->

Most classes exist to hold data. `@dataclass` removes the boilerplate:

```python
from dataclasses import dataclass, field


@dataclass
class Point:
    x: float
    y: float
    tags: list[str] = field(default_factory=list)    # ← NOT tags: list = []
```

## Step 5: Dataclasses: generated methods and options
<!-- bite: 9a4d0b04-fec8-4232-8b6b-be8309319a85 -->

You get `__init__`, `__repr__` and `__eq__` generated. Options worth knowing — each decorator below on its own class, combinable freely:

```python
from dataclasses import dataclass


@dataclass(frozen=True)    # immutable, and hashable — use this by default
class FrozenExample:
    x: int


@dataclass(slots=True)     # no __dict__: less memory, faster attribute access (3.10+)
class SlottedExample:
    x: int


@dataclass(kw_only=True)   # all fields keyword-only (3.10+)
class KeywordExample:
    x: int
```

## Step 5: Dataclasses: the hashability caution
<!-- bite: 803728cb-ce7c-4a1d-a308-7fd7a64476db -->

One caution the word "hashable" hides: the frozen hash is generated from the fields, so a frozen class with a *list* field is unhashable in practice — hashing it raises `TypeError`. Keep frozen fields hashable (tuples, strings, numbers) when hashing matters; worked example 3 shows both halves.

## Step 5: Dataclasses: the factory fix
<!-- bite: 4064d566-9dc6-49c6-b042-c1528f0f6d30 -->

**`field(default_factory=list)` is how you avoid the mutable-default bug** — the dataclass machinery calls the factory per instance. A bare `= []` is a runtime error, which is a rare case of Python protecting you from that mistake.

## Step 5: Dataclasses: NamedTuple and pydantic
<!-- bite: c38921b7-616e-478a-9b33-fecf5e209faf -->

The alternatives: **`NamedTuple`** for immutable positional records, and **`pydantic`** when the data comes from *outside* your program and needs validating and parsing → [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]] is built on it.

**Done when** you can write the `Point` declaration with the factory form, and say what breaks if `= []` replaces it.

## Step 6: Inheritance and the MRO
<!-- bite: 96d6beec-1195-48d2-8636-72b137efca96 -->

Python has multiple inheritance, resolved by the **C3 linearisation** — the method resolution order. Fragment — `A` and `B` stand for your own base classes, so this is the shape, not a standalone program:

```python
class C(A, B): ...
C.__mro__          # the exact order attribute lookup follows
```

`super()` doesn't mean "my parent" — it means **"the next class in the MRO"**, which in multiple inheritance is not necessarily a parent at all. Always call `super().__init__()` in a class designed to be inherited from.

## Step 6: Inheritance: contracts with abc and Protocol
<!-- bite: 7efc3829-3bcd-4fad-afb5-b3fb7be99de8 -->

**Prefer composition** → [[programming-fundamentals/13-objects-and-classes|note 13]]. Where you do want a contract, use `abc`:

```python
from abc import ABC, abstractmethod


class Storage(ABC):
    @abstractmethod
    def save(self, data): ...       # subclass must implement or can't instantiate
```

Or, better for duck-typed code, a **`Protocol`** — structural typing, no inheritance required → [[languages/06-python/08-typing-and-type-hints|note 08]].

**Done when** you can predict where `super()` inside `Washer` lands in the worked example below — before reading its trace.

## Worked example 1: Account shared state, and the basket trap lived twice
<!-- bite: 8a72803d-9c02-4cc7-90ce-ce48c9b2b5c8 -->

Save as `account.py` and run it. Predict each line first:

```python
class Account:
    interest_rate = 0.02

    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount

    @classmethod
    def from_dict(cls, data):
        return cls(data["owner"], data["balance"])

    @staticmethod
    def validate(amount):
        return amount > 0


ada = Account.from_dict({"owner": "Ada", "balance": 100})
ada.deposit(50)
print(ada.owner, ada.balance, ada.interest_rate)
print("validate:", ada.validate(10), ada.validate(0))


class Basket:
    items = []              # ✗ SHARED by every instance

    def add(self, item):
        self.items.append(item)


first, second = Basket(), Basket()
first.add("rice")
print("shared basket trap:", second.items)


class BasketFixed:
    def __init__(self):
        self.items = []

    def add(self, item):
        self.items.append(item)


fixed_first, fixed_second = BasketFixed(), BasketFixed()
fixed_first.add("rice")
print("fixed in __init__:", fixed_second.items)
```

## Worked example 1: Account shared state: the trace
<!-- bite: 99287474-4a87-442d-b186-1821a15d86a2 -->

Trace it: `from_dict` builds through `cls`, so the balance starts at $100$; `deposit` moves only Ada's instance balance to $150$, while `interest_rate` is read off the class, shared. The trap basket prints `["rice"]` on the *second*, untouched basket — the list lives on the class. The fixed basket prints `[]`: mutable state in `__init__` belongs to each instance, exactly like [[languages/06-python/02-the-data-model|lesson 02]]'s default-argument fix wearing its other hat.

## Worked example 2: Money, the protocols in one class
<!-- bite: d85776b3-3892-43e2-a639-71e4187434d2 -->

Save as `money.py` and run it:

```python
class Money:
    def __init__(self, pence):
        self.pence = pence

    def __repr__(self):
        return f"Money({self.pence})"          # for developers

    def __str__(self):
        return f"£{self.pence / 100:.2f}"      # for users

    def __eq__(self, other):
        return isinstance(other, Money) and self.pence == other.pence

    def __hash__(self):
        return hash(self.pence)                # needed because __eq__ is defined

    def __lt__(self, other):
        return self.pence < other.pence

    def __add__(self, other):
        return Money(self.pence + other.pence)


a = Money(150)
b = Money(50)
print("repr in a list:", [a])
print("str for users:", str(a))
print("a + b:", a + b)
print("a == Money(150):", a == Money(150))
print("total in a set:", len({a, Money(150), b}))
print("sorted:", sorted([b, a]))
```

## Worked example 2: Money, the protocols in one class: the trace
<!-- bite: d41f6168-9815-46b8-bb10-cf17268b952b -->

Trace it operation by operation: printing the list `[a]` asks for `__repr__`, giving `Money(150)`; `str(a)` asks for `__str__`, giving the user form; `a + b` calls `__add__` and returns a *new* `Money` holding $150 + 50 = 200$ pence; equality compares pence through `__eq__`; the set keeps two distinct monies because equal monies hash equally through `__hash__` and then dedupe; `sorted` calls `__lt__` pairwise, lowest first. Remove `__hash__` and Python sets it to `None` — the set line would raise `TypeError` for unhashable `Money`, which is the trap stated in step 2, observed.

## Worked example 3: a validated Circle and a frozen Point
<!-- bite: a1301ddd-6de4-4ec3-a986-5d111d4baf3b -->

Save as `circle_point.py` and run it:

```python
from dataclasses import dataclass


class Circle:
    def __init__(self, radius):
        self._radius = radius

    @property
    def radius(self):
        return self._radius

    @radius.setter
    def radius(self, value):
        if value <= 0:
            raise ValueError("radius must be positive")
        self._radius = value

    @property
    def area(self):
        return 3.14159 * self._radius ** 2


c = Circle(5)
print("area at radius 5:", c.area)
try:
    c.radius = -1
except ValueError as err:
    print("setter refused:", err)


@dataclass(frozen=True, slots=True, kw_only=True)
class Point:
    x: float
    y: float
    tags: tuple[str, ...] = ()


p = Point(x=1.0, y=2.0)
print("point:", p)
print("equal and hashable:", p == Point(x=1.0, y=2.0), len({p, Point(x=1.0, y=2.0)}))
print("slots: has __dict__:", hasattr(p, "__dict__"))
try:
    Point(1.0, 2.0)
except TypeError as err:
    print("kw_only refused positional:", type(err).__name__)
try:
    p.x = 9.0
except Exception as err:
    print("frozen refused:", type(err).__name__)
```

## Worked example 3: a validated Circle and a frozen Point: the trace
<!-- bite: 833d5466-6bea-469f-a9ec-92fbfdc7bc6a -->

Trace it: `c.area` computes $3.14159 \times 5^2$ with no call syntax at the read site; the setter intercepts `c.radius = -1` and raises before anything is stored. The frozen `Point` compares equal by generated `__eq__`, hashes by generated `__hash__` from its (hashable) fields — so the set holds one entry, but note `tags` had to be a tuple: as step 5 warned, a frozen class with a list field raises `TypeError` when hashed. Positional construction is refused by `kw_only`, slots leave no `__dict__`, and reassignment on the frozen point raises `FrozenInstanceError`. The per-instance list independence from `default_factory` is step 5's non-frozen `Point` and the practice contract below.

## Worked example 4: the MRO, computed and then walked
<!-- bite: 24b8b591-e199-4846-8b11-ec7d20137b1d -->

Save as `mro_walk.py` and run it. The class order printed is computed by CPython itself — it is not typed in anywhere:

```python
calls = []


class Appliance:
    def __init__(self):
        calls.append("Appliance")
        super().__init__()


class Washer(Appliance):
    def __init__(self):
        calls.append("Washer")
        super().__init__()


class Dryer(Appliance):
    def __init__(self):
        calls.append("Dryer")
        super().__init__()


class WasherDryer(Washer, Dryer):
    def __init__(self):
        calls.append("WasherDryer")
        super().__init__()


print([cls.__name__ for cls in WasherDryer.__mro__])
WasherDryer()
print("cooperative __init__ order:", calls)
assert calls == [cls.__name__ for cls in WasherDryer.__mro__[:-1]]
```

## Worked example 4: the MRO: the C3 trace
<!-- bite: a2e7e2c5-5c53-4aa0-b1d2-8e6bbeab324e -->

Now the C3 linearisation by hand, one operation per line. Writing $W$ = Washer, $D$ = Dryer, $A$ = Appliance: start from $L[Washer] = [W, A, object]$, $L[Dryer] = [D, A, object]$, and the bases list $[W, D]$.

1. Take $W$: it heads the first list and the bases list, and stands in no tail.
2. Next head $A$ is skipped for now: $A$ stands in the tail of the second list.
3. Take $D$: it now heads the second list and the bases list, and stands in no tail.
4. Take $A$: with $D$ gone, $A$ heads every remaining list.
5. Take $object$: last, always.

$L[WasherDryer] = [WasherDryer, W, D, A, object]$ — exactly what the program printed. And the walk proves what `super()` means: `Washer.__init__` called `super().__init__()`, and the *next class in that order after Washer is Dryer* — not Washer's parent `Appliance`. Dryer ran third. In multiple inheritance, following `super()` cooperatively is the only way the whole chain runs exactly once.

## Seeing the method resolution order
<!-- bite: 94138ac3-2254-4f03-a14b-9b24e3e9c353 -->

The computed order, with Washer's `super()` landing on Dryer — the shared parent comes third, not second.

![The method resolution order of WasherDryer computed as WasherDryer then Washer then Dryer then Appliance then object, with cooperative super calls running in exactly that order so Washer super reaches Dryer rather than its parent Appliance](images/py-mro-linearization.svg)

## The Python in this lesson
<!-- bite: 1478f70e-3354-47ed-9c0c-a8179d9b0117 -->

1. **`__init__` and `self`**: Instance state is born here, on explicit parameters. `account.deposit(50)` is `Account.deposit(account, 50)` written short.
2. **`@classmethod` / `@staticmethod`**: `cls(data...)` builds through the class (alternative constructors); a staticmethod is a namespaced function taking neither `self` nor `cls`.
3. **The dunder protocols**: `__repr__` for developers, `__str__` for users, `__eq__` with its obligatory `__hash__`, `__lt__` for sorting, `__add__` returning a new object.
4. **`@property` with a setter**: Plain attribute syntax outside, validation inside — call sites never learn the difference.
5. **`field(default_factory=list)`**: Per-instance mutable defaults for dataclasses, the machinery-enforced version of [[languages/06-python/02-the-data-model|lesson 02]]'s fix.
6. **`__mro__` and cooperative `super()`**: The lookup order Python computed, and the chain that walks it — each class calls the next, whoever the next is.

## Common pitfalls and traps
<!-- bite: 18a11066-8faa-45fb-897f-f07ca13bcad4 -->

1. **Mutable class attributes.** `items = []` at class level is shared by every instance, mutating through one shows in all. Mutable state goes in `__init__`.
2. **`__eq__` without `__hash__`.** Python sets `__hash__` to `None`; the objects become unhashable and sets and dict keys refuse them. Equal objects must hash equally.
3. **Skipping `__repr__`.** The default `<__main__.X object at 0x...>` tells you nothing in the REPL, in a list, or in a log line — precisely where you needed it.
4. **Dataclass `= []`.** A bare mutable default is a `ValueError` at class creation. `field(default_factory=list)` is the per-instance form.
5. **`super()` assumed to mean parent.** It means next in the MRO — in `WasherDryer`, Washer's `super()` is Dryer. Always chain cooperatively in inheritable classes.
6. **Privacy theatre.** `_name` is agreement and `__name` is mangling against accidental collision; neither is enforcement. Relying on either for security is relying on nothing.
7. **Inheritance where composition fits.** A contract is better served by an `abc` base or a `Protocol`; reuse that drags a parent behind it wants an object inside, not a parent behind.

## Check your understanding
<!-- bite: 6a7fc0f5-e2bc-4329-99cb-5e04398a4f24 -->

Try each one before you open the answer.

1. <!-- q: mcq id="858fe1d4" -->
   What does `__repr__` exist for, above all?

   - [x] Developer-facing text: the REPL, debuggers, lists and log lines
   - [ ] User-facing prices and labels in an interface
   - [ ] Nothing — `__str__` covers every display

   <details><summary>Answer</summary>

   Developer-facing text. `__str__` is the user form; `__repr__` is what you see when you are hunting a bug, and the default object dump wastes that moment.

   </details>

2. <!-- q: exact id="7a5185ed" answer="None" -->
   A class defines `__eq__` but no `__hash__`. What does Python set its `__hash__` to?

   <details><summary>Answer</summary>

   `None` — the objects become unhashable, so sets and dictionary keys refuse them. Define `__hash__` alongside `__eq__`, with equal objects hashing equally.

   </details>

3. <!-- q: gap id="3297ea28" answers="property" -->
   `c.area` reads like a field but computes its value. `area` is a read-only ___.

   <details><summary>Answer</summary>

   A property. The read runs its getter with no call syntax at the site; a setter form would intercept writes the same way, which is how validation arrives without getters.

   </details>

4. <!-- q: open id="3398e8aa" -->
   Two `Basket` instances from step 1's trap version look separate, yet `second.items` shows what `first` added. Explain, and give the one-place fix.

   <details><summary>Answer</summary>

   `items` lives on the class, so both instances share the one list and `append` mutates it for everyone. The fix is to create `self.items = []` in `__init__`, putting mutable state on the instance — the same fix as the mutable default argument.

   </details>

5. <!-- q: mcq id="3052218e" -->
   Inside `Washer` in a `WasherDryer(Washer, Dryer)` hierarchy, `super().__init__()` calls:

   - [ ] `Appliance.__init__` — Washer's parent
   - [x] `Dryer.__init__` — the next class in the MRO
   - [ ] `WasherDryer.__init__` — the class itself

   <details><summary>Answer</summary>

   `Dryer.__init__`. `super()` means next in the method resolution order, $[WasherDryer, Washer, Dryer, Appliance, object]$ — in multiple inheritance that is not necessarily a parent.

   </details>

6. <!-- q: exact id="7246c357" answer="__dict__" accept="dict" -->
   A `@dataclass(slots=True)` instance has no what — the per-instance attribute dictionary is dropped?

   <details><summary>Answer</summary>

   `__dict__`. Slots store attributes in fixed slots instead: less memory and faster access ($3.10+$), at the price of no ad-hoc new attributes.

   </details>

## Check your understanding: worked problems
<!-- bite: 159fbf7d-3bff-4337-90ff-630883943f22 -->

1. <!-- q: exact id="5f498f59" answer="200" -->
   `Money(150) + Money(50)` with worked example 2's `__add__` — how many pence does the result hold?

   <details><summary>Answer</summary>

   $200 = 150 + 50$: one addition, producing a new `Money`. The operands are untouched — `__add__` returns a fresh object rather than mutating.

   </details>

2. <!-- q: exact id="c1fd2f86" answer="2" -->
   In $[WasherDryer, Washer, Dryer, Appliance, object]$, at which zero-based position does `Dryer` stand — that is, what is its counting place when the first class is position $0$?

   <details><summary>Answer</summary>

   $2$: WasherDryer $0$, Washer $1$, Dryer $2$ — which is exactly why Washer's `super()` reaches Dryer and not the parent Appliance at position $3$.

   </details>

3. <!-- q: exact id="3720eb85" answer="0" -->
   Two points `Point(x=1.0, y=2.0)` are built from the frozen dataclass of worked example 3, which uses `field(default_factory=list)` for `tags`. After `p.tags.append("a")`, how many items does `q.tags` hold?

   <details><summary>Answer</summary>

   $0$: the factory is called per instance, so `q.tags` is its own empty list, untouched by the append to `p.tags`. A shared list would have shown $1$ — that is the mutable-default bug the factory exists to prevent.

   </details>

4. <!-- q: open id="09bc0398" -->
   A `Circle` built with `radius` validation in `__init__` only (`if radius <= 0: raise`) is later assigned `c.radius = -5` with no error. Name the missing mechanism, and say what the call sites need in order to gain the protection.

   <details><summary>Answer</summary>

   A property setter: `__init__` guards construction only, and a plain attribute accepts any later write. Converting `radius` to a property with a setter intercepts the assignment — and nothing at the call sites changes, which is the whole point of properties over getters.

   </details>

## Practice — independent task
<!-- bite: f4cab5cb-953b-4866-a532-e0663fcc30fe -->

In `python-course/`, build `parcel.py` to this contract, in your own code:

1. A frozen, slotted, keyword-only dataclass `Parcel` with fields `name: str`, `grams: int` and `tags: list[str]` defaulted through a factory. `Parcel(name="rice", grams=500)` must work; `Parcel("rice", 500)` must not.
2. A read-only property `label` returning the name in upper case, and a computed property `kg` returning `grams / 1000`.
3. A `__repr__` of the dataclass's own making must show the field values; adding a line to `tags` on one parcel must leave a second parcel's `tags` empty; assigning to `grams` must raise.

**Done when** your checks print the parcel's repr with `rice` and `500` visible, `label` gives `RICE`, `kg` gives $0.5$, the two `tags` lists are independent, positional construction is refused, and reassignment raises `FrozenInstanceError` — each shown by a check you wrote, not by copying worked example 3.

## Your project so far
<!-- bite: db431415-e4c6-4c90-935a-99fce659e287 -->

```text
python-course/
├── .venv/                 ← this project's own interpreter link and site-packages; never shared
├── .gitignore             ← names .venv, because the environment is build output
├── pyproject.toml         ← declared ranges: the floor version and the packages accepted
├── hello.py               ← lesson 01: reports the interpreter it ran on
├── enumerate_check.py     ← lesson 01: range-with-index against enumerate
├── aliasing.py            ← lesson 02: one list, two names; rebinds on ints
├── identity_check.py      ← lesson 02: equal is not identical
├── basket_default.py      ← lesson 02: the default that remembers, and its fix
├── copying_check.py       ← lesson 02: shallow shares, deep separates
├── string_cost.py         ← lesson 03: modelled copy count, += against join
├── scan_cost.py           ← lesson 03: counted list scan against a set probe
├── grouping.py            ← lesson 03: defaultdict grouping, Counter top two
├── dedupe_order.py        ← lesson 03: dedupe that keeps first-seen order
├── args_packing.py        ← lesson 04: every parameter kind, direct and unpacked
├── passing_trace.py       ← lesson 04: mutation seen, rebinding unseen
├── legb_trace.py          ← lesson 04: enclosing found, global and nonlocal fixes
├── closure_binding.py     ← lesson 04: captured variables, the late-binding fix
├── account.py             ← worked example 1: Account, plus the basket trap and its fix
├── money.py               ← worked example 2: repr, str, eq, hash, lt, add on Money
├── circle_point.py        ← worked example 3: property validation, frozen slotted Point
└── mro_walk.py            ← worked example 4: computed MRO, cooperative super() chain
```

## Tradeoffs, limits and extensions
<!-- bite: 330af6ac-6783-48b4-82da-60b39941507c -->

Protocols over declarations buy plug-compatibility with everything — `collections.abc`, the standard library, other people's classes — at the price of runtime failure where a declared interface would fail at compile time: a missing `__len__` is a `TypeError` at the `len()` call, far from the class. Composition keeps classes small and contracts honest; inheritance earns its keep for genuine is-a hierarchies traversed cooperatively through the MRO. Where a contract truly is wanted, an `@abstractmethod` base enforces it at instantiation and a `Protocol` enforces it structurally without any inheritance at all. Privacy remains a convention — powerful for testing and debugging precisely because nothing is sealed.

## Before moving on
<!-- bite: 7e1ef775-854b-4704-b67e-452eafce2086 -->

Accounts share a rate and keep separate balances, money adds and sorts itself, circles validate their radius, points freeze, and `Washer`'s `super()` lands on `Dryer` exactly as the computed order promised. One protocol from step 2 was only sketched — `__iter__` — and it is the one underneath every `for` loop in the language.

**Next:** [[languages/06-python/06-iterators-generators-and-comprehensions|06 — Iterators, Generators and Comprehensions]]. The iterator protocol behind every `for`, suspended functions, and processing data one item at a time.

## Related
<!-- bite: 80639205-28f0-47fb-bb57-fe7a8cd06eac -->
- [[languages/06-python/08-typing-and-type-hints|typing]] — Protocols and generics
- [[languages/06-python/07-decorators-and-context-managers|decorators]] — `@property` is one
- [[programming-fundamentals/13-objects-and-classes|objects and classes]] — the concepts, language-agnostic
- [[concepts/02-design-patterns/index|design patterns]] — many of which Python makes trivial or unnecessary

## About this lesson
<!-- bite: 44399b23-d6bf-4824-82ee-ee8475b16db9 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` using only the standard library — `account.py`, `money.py`, `circle_point.py` and `mro_walk.py`, with the MRO computed by CPython and asserted against the hand-computed C3 order in `scripts/diagrams/python_course.py` before the picture was drawn. Two step fences are labelled fragments (the protocol sketch with `...` bodies, exercised complete for `Money` in worked example 2, and the `C(A, B)` shape). The bare `tags = []` dataclass error, the frozen/slots behaviour, and the `__eq__`-without-`__hash__` unhashability were each run, not merely stated.
- **Level:** Intermediate. Dunder methods, properties, dataclasses, and why Python's OOP is a set of *protocols* rather than a set of *declarations*.

*Source: [reference] — from the Python data model documentation.*
