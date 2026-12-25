---
id: 5e68d73c-806f-42e5-b3b2-48bd87280ab5
---

# Modules and Project Layout

**A module is a Go project with its dependencies declared in go.mod; layout is the folder arrangement inside it.**

## Before you start
<!-- bite: 0fc7b3ed-a6c3-42a2-bce9-4b04c4ffcafe -->

You need the `menu/` module from [[languages/02-go/11-testing-and-benchmarking|11 — Testing and Benchmarking]]: a flat `main.go` beside `main_test.go`, `bench_test.go` and `fuzz_test.go`, all in package `main`, already declared as module `menu` by the `go mod init` of [[languages/02-go/01-installing-and-setting-up-go|lesson 01]]. You should be able to say what exported and unexported mean, because restructuring this programme is mostly a lesson in what crosses a package boundary, and what `go test ./...` ran over in the previous lesson, because the same command must pass after the folders move. → [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]] · [[languages/02-go/11-testing-and-benchmarking|Testing and Benchmarking]]

After this lesson you will be able to:

1. Read a `go.mod` — module path, Go version line, requirements — and say what `go.sum` guarantees that `go.mod` does not.
2. Predict the version minimal version selection builds with when two requirements disagree, and explain why no lockfile is needed for that prediction.
3. Explain semantic import versioning: why a major version at $2$ or above appears in the import path, and what that lets coexist.
4. Restructure the flat menu programme into `cmd/menu` plus `internal/menu`, move its tests with it, and run, vet and test the result — while saying why `pkg/` is a convention, not an official requirement.

## What modules and layout are
<!-- bite: 6c8a9692-4b09-4222-a555-db5a6b143845 -->

The menu programme so far has been one folder pretending to be a project: files beside each other, imports reaching only into the standard library, and a module file written once in [[languages/02-go/01-installing-and-setting-up-go|lesson 01]] and never read since. But what makes that folder a *project* — something a stranger can clone, build, and depend on at a known version? Two things, and they are this lesson's whole subject. The module is the project's declared identity and dependency list, in `go.mod`. The layout is the arrangement of packages inside it, which the compiler enforces as import rules. Identity first, then arrangement.

## Think of it like this
<!-- bite: 8dabdaf8-b056-462b-980b-3b2a7cdc8c5f -->

Think of a restaurant's street address and floor plan. The address — module path — is how suppliers find the kitchen and how delivery labels read; the floor plan — layout — decides which corridor the health inspector may walk and which storeroom only staff may enter. The recipes (the code) are neither; they are what the building exists for.

**Where the analogy stops working.** A street address identifies a building to outsiders, but a module path is also the import prefix inside the code itself: rename the module and every internal import breaks, which no change of street name ever did to a kitchen's pantry labels. Layout, likewise, is not drawn after the fact — `internal/` is enforced by the import checker at compile time, a locked storeroom the compiler actually locks.

## Where we stopped
<!-- bite: 1aac3607-8228-4882-a5aa-d69f90e59491 -->

`menu/` holds the [[languages/02-go/11-testing-and-benchmarking|lesson 11]] module: `main.go` with the handler taking a `DishLookup`, and the three test files beside it, `go.mod` declaring `module menu` from [[languages/02-go/01-installing-and-setting-up-go|lesson 01]]. `menu-experiments/` holds the forty standalone programmes from [[languages/02-go/02-language-fundamentals|lesson 02]] to [[languages/02-go/10-the-standard-library|lesson 10]], outside the module. This lesson reads that `go.mod` properly, works the version-selection rule over concrete numbers, and then restructures the same programme — same behaviour, same tests — into `cmd/menu/main.go` plus `internal/menu`, so the layout argument is made on code that already runs rather than on a diagram.

## Terms used in this lesson
<!-- bite: 8de6f63b-e7c3-4f10-9d90-6ca9def9c2a5 -->

1. **Module**: A collection of Go packages declared together in a `go.mod` file at the project root. The module is the unit Go versions, downloads and builds against.
2. **Module path**: The name declared on the `module` line — a URL-shaped string such as `github.com/go-chi/chi/v5`, or the thread's plain `menu`. It is both identity and, for fetched dependencies, address.
3. **`go.mod`**: The file recording the module path, the Go version line, and every required dependency with its selected version. Versions are pinned here.
4. **`go.sum`**: The checksum file beside `go.mod`, recording cryptographic hashes of module contents so a dependency cannot be swapped underneath a build. It pins nothing by itself; it verifies.
5. **Minimal version selection**: Go's rule for choosing dependency versions — the lowest version satisfying every requirement in the graph, never the newest available.
## Terms used in this lesson: continued
<!-- bite: a6027269-457f-43ad-92df-faf0b0896a37 -->

6. **Semantic import versioning**: The rule that a major version of $2$ or above must appear in the module path itself (`/v2`, `/v5`), so incompatible majors are different modules that can coexist in one build.
7. **Package**: A directory of Go files sharing one package name. There is no nesting relationship between packages: `foo/bar` is a different package from `foo`, not its child.
8. **`internal/` package**: A package under a directory named `internal`, importable only by code rooted at the parent of `internal`. It is enforced by the toolchain, not by convention.

## Modules
<!-- bite: bd0fb1d2-caeb-4bd1-bc56-ab906728238a -->

```bash
go mod init github.com/kingsleydaprime/myservice
```

The module path is a **URL**, because that's how Go fetches dependencies — there's no central registry like npm or Maven Central. `go get github.com/foo/bar` fetches from GitHub directly (via a module proxy, by default).

The menu thread's own declaration, from [[languages/02-go/01-installing-and-setting-up-go|lesson 01]], is plainer — and running `go mod init menu` in a fresh folder on the recording machine wrote exactly this, trimmed to its two lines:

```text
module menu

go 1.26.10
```

That second line, the Go version line, is a *recorded example*: it is the version of the toolchain that ran `init` on that machine, written down as the minimum language version the module now declares. It is not a pin a reader must match — the module commands in this lesson are all named without versions, and only this recorded output carries one.

## Modules: the dependency commands
<!-- bite: 493f5a86-1faf-4d5e-a64d-261ab0cfdf1b -->

This block is a **fragment** — the command shapes a project with real dependencies uses; none of the network-fetching lines was run for the menu thread, which stays standard-library only, and the two lines that were run are named after the block:

```bash
go get github.com/go-chi/chi/v5      # add or upgrade
go get -u ./...                      # upgrade all (minor/patch)
go get example.com/pkg@v1.2.3        # pin exactly
go get example.com/pkg@none          # remove
go mod tidy                          # add what's imported, drop what isn't
go mod download
go mod why github.com/x/y            # WHY is this in my graph?
go mod graph                         # the full dependency graph
```

`go mod tidy` before every commit. It's the `npm prune` you never remember to run, and it's fast enough to be a pre-commit hook.

**`go.sum` is a checksum file, not a lockfile.** Versions are pinned in `go.mod`; `go.sum` records cryptographic hashes so a dependency can't be swapped underneath you. Commit both. Verification runs against the public checksum database by default, which is a meaningfully stronger [[devops/05-ci-cd/13-pipeline-security|supply-chain]] story than npm's.

## Modules: the menu module, inspected
<!-- bite: 6e6c69c9-84dc-4002-9d38-8d581c8c0450 -->

Run inside the flat `menu/` module from [[languages/02-go/11-testing-and-benchmarking|lesson 11]] — these two were run, standard library only:

```bash
go mod tidy
go list ./...
go mod graph
```

`go list ./...` printed the one package `menu`. `go mod graph` printed the recorded graph for this dependency-free module, trimmed:

```text
menu go@1.26.10
go@1.26.10 toolchain@go1.26.10
```

Read that as the selection rule already visible at zero dependencies: the module selects the toolchain's own Go line, nothing floats, and the graph has exactly the edges the project declares. A module with dependencies prints one edge per requirement, which is the graph the next section's rule reads.

## Minimal Version Selection
<!-- bite: ecc5dad9-2948-4f9c-81e0-9990b9a43bc3 -->

The rule that surprises people coming from npm:

> Go builds with the **lowest** version that satisfies every requirement, not the highest available.

If your module needs `foo v1.2.0` and a dependency needs `foo v1.4.0`, you get **v1.4.0** — the minimum that satisfies both. Not v1.9.0, even if it exists.

Work it one requirement at a time, the way the builder does. The requirements on `foo` are $1.2.0$ and $1.4.0$. The lowest version satisfying the first alone is $1.2.0$; satisfying the second alone it is $1.4.0$; satisfying *both* is the larger of the two minimums, $1.4.0$ — and $1.9.0$ enters no comparison, because no requirement names it. Upgrades therefore happen only when some requirement in the graph moves, which is the reproducibility the next paragraph claims.

The consequence is that **builds are reproducible without a lockfile**. Adding a dependency never silently upgrades an unrelated one. Upgrades only happen when you ask for them, which is the opposite of the npm default and much calmer to operate.

## Seeing selection choose
<!-- bite: 7b072022-ab62-4e4b-bb5b-6ab2f37fbcf9 -->

The two requirements, the selected minimum and the unselected newest as one picture, with the restructured menu packages from later in this lesson alongside:

![Module version selection pictured: the main module requires foo at version 1.2.0 and a dependency requires foo at 1.4.0 so the build selects 1.4.0 the lowest version satisfying both rather than the newest 1.9.0, while the recorded go list output names menu/cmd/menu and menu/internal/menu from the module menu whose go.mod recorded example reads go 1.26.10, and a new major version carries its suffix in the import path so versions can coexist](images/go-module-selection.svg)

## Semantic import versioning
<!-- bite: f6f0e22b-6769-4699-b739-22cbc05d2704 -->

The other rule that catches people:

> **A major version ≥ 2 must appear in the import path.**

```text
github.com/go-chi/chi/v5      ← the /v5 is part of the path
```

This is why you see `/v2`, `/v5` in import paths. It means v1 and v5 of the same library can coexist in one build — a real advantage during migrations — at the cost of a module path that has to change on every major release. It's the mechanism that makes "diamond dependency" conflicts rare in Go.

The cost side deserves its sentence: publishing a $v2$ means the module path itself changes — a `/v2` suffix on the repository's module line — so every consumer's `go.mod` and imports change with it. Go accepts that friction deliberately, because the alternative (one path, incompatible APIs, build breakage resolved by whoever blinks last) is the diamond this rule exists to dissolve.

## Package rules
<!-- bite: 1781d0df-94c1-4cee-bd7c-36f317767bcc -->

A **package** is a directory. All files in it share one package name, and there's no nesting relationship: `foo/bar` is not a sub-package of `foo`, just a different package.

**Capitalisation is the visibility mechanism.** No `public`/`private` keywords:

```go
func Exported() { }   // visible outside the package
func unexported() { } // package-only
type User struct {
	Name string // marshalled by encoding/json
	email string // not — and json is silent about it
}
```

This is a **fragment** — the shapes, with empty bodies; the restructured programme below runs the same rule across a real package boundary, where `statusFor` must become `StatusFor` to be callable from `cmd/`.

## Package rules: internal, vendor and naming
<!-- bite: 5d776129-e580-4083-8da1-2508de376325 -->

Two special directory names the toolchain enforces:

- **`internal/`** — importable only by code rooted at its parent. `myservice/internal/store` is invisible to anyone importing your module. This is the only real access control Go has above package level, and it's the right default for application code.
- **`vendor/`** — if present, `go build` uses it instead of the module cache. `go mod vendor` creates it. Mostly obsolete now that the proxy and checksum DB exist; still used where builds must run with no network.

Package names should be short, lowercase, no underscores, and **not** repeat in the identifier: `http.Server`, not `http.HTTPServer`. `chi.NewRouter()` reads well; `chi.NewChiRouter()` doesn't. A package named `util` or `common` is a design smell — it means you haven't decided what it's for.

## Layout
<!-- bite: b6adaa30-f16d-440b-a911-ec989fda8cc4 -->

This is contentious, so here's the honest version.

**`golang-standards/project-layout`** is the repo everyone links, with `cmd/`, `pkg/`, `internal/`, `api/`, `configs/`, `build/`. It is **not official** — the name is misleading and the Go team has explicitly said so. Following it for a small service gives you eleven directories holding four files.

**What's actually agreed:**

```text
myservice/
├── go.mod
├── main.go              ← for a single binary, this is fine
├── cmd/
│   ├── api/main.go      ← use cmd/ only when you have MULTIPLE binaries
│   └── worker/main.go
└── internal/
    ├── user/            ← by FEATURE: handler, service, store together
    │   ├── handler.go
    │   ├── service.go
    │   └── store.go
    └── order/
```

## Layout: the agreed shape, by feature
<!-- bite: 277b26ed-db0b-45d9-a34d-330a62cf8160 -->

- **`cmd/<name>/main.go`** — one directory per binary. Skip it entirely if you have one.
- **`internal/`** — everything else, unless you're publishing a library.
- **`pkg/`** — a convention for "importable by others". Widely considered unnecessary; if it's importable, just put it at the top level.
- **Organise by feature, not by layer.** `internal/user/` beats `internal/handlers/`, `internal/services/`, `internal/repositories/` — adding a feature touches one directory instead of three, and Go's package-level visibility actually enforces the boundary. → [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature]]

## Layout: start flat
<!-- bite: db02f388-0dc3-40ca-b046-ff65f4c8e90d -->

**Start flat.** A `main.go` and a couple of packages is a perfectly good Go service. Structure when the flatness hurts, not before — the cost of moving a file is one `git mv` and the compiler telling you what broke.

The menu programme is the case where flatness starts to hurt in the instructive way: one `package main` now holds the types, the handler, the parser and the tests, so nothing can be imported without the binary, and `main`'s helpers are invisible to everything. The restructure below is that pain answered — and, per the rule above, it is done here deliberately as a teaching move on code that already passes its tests, not as advice to restructure every flat programme on sight.

## The restructured programme: the library package
<!-- bite: 69e9d0f5-75d8-4980-97b1-767481aa87a4 -->

Step 1 — create `internal/menu/menu.go` holding everything that is not the binary: the types, the lookup, the handler builder, the parser, and the generics from [[languages/02-go/09-generics|lesson 09]], with the names that must cross the package boundary capitalised (`StatusFor`, `DiscountedReport`, `NewMux`). This file is complete as a package in the module; it is not a runnable programme on its own. Run the module commands after step $3$:

```go
package menu

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"strconv"
	"strings"
)

var ErrNotFound = errors.New("not found")

type Item struct {
	Name       string `json:"name"`
	PriceCents int    `json:"price_cents"`
}

type Menu struct {
	Items []Item
}

func (m *Menu) Find(name string) (Item, error) {
	for _, it := range m.Items {
		if it.Name == name {
			return it, nil
		}
	}
	return Item{}, fmt.Errorf("looking up %s: %w", name, ErrNotFound)
}

type DishLookup interface {
	Find(name string) (Item, error)
}

func StatusFor(err error) int {
	if errors.Is(err, ErrNotFound) {
		return http.StatusNotFound
	}
	return http.StatusInternalServerError
}

func DiscountedCents(price int) int {
	return price - price/10
}

func DiscountedReport(ctx context.Context, items []Item) ([]string, error) {
	var lines []string
	for _, it := range items {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		lines = append(lines, fmt.Sprintf("%s %d", it.Name, DiscountedCents(it.PriceCents)))
	}
	return lines, nil
}

func NewMux(lookup DishLookup) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /dishes/{name}", func(w http.ResponseWriter, r *http.Request) {
		item, err := lookup.Find(r.PathValue("name"))
		w.Header().Set("Content-Type", "application/json")
		if err != nil {
			status := StatusFor(err)
			message := "internal error"
			if status == http.StatusNotFound {
				message = "not found"
			}
			w.WriteHeader(status)
			_ = json.NewEncoder(w).Encode(map[string]string{"error": message})
			return
		}
		_ = json.NewEncoder(w).Encode(item)
	})
	return mux
}

type Number interface {
	~int | ~int8 | ~int16 | ~int32 | ~int64 | ~float32 | ~float64
}

func Sum[T Number](nums []T) T {
	var total T
	for _, n := range nums {
		total += n
	}
	return total
}

func Map[T, U any](in []T, f func(T) U) []U {
	out := make([]U, 0, len(in))
	for _, v := range in {
		out = append(out, f(v))
	}
	return out
}

func ParseDishLine(s string) (Item, error) {
	name, priceText, ok := strings.Cut(s, ":")
	if !ok || name == "" {
		return Item{}, fmt.Errorf("parsing dish line %q: want name:price", s)
	}
	price, err := strconv.Atoi(priceText)
	if err != nil {
		return Item{}, fmt.Errorf("parsing dish line %q: %w", s, err)
	}
	if price < 0 {
		return Item{}, fmt.Errorf("parsing dish line %q: price must not be negative", s)
	}
	return Item{Name: name, PriceCents: price}, nil
}

func FormatDishLine(it Item) string {
	return it.Name + ":" + strconv.Itoa(it.PriceCents)
}
```

Notice what the boundary forced. `statusFor`, `discountedReport` and `newMux` were unexported in `package main` and callable from anywhere in that one package; across a directory they are invisible until capitalised, which is the visibility rule doing layout work — the exported set above is now a deliberate API surface, readable in one screen, instead of every helper being reachable by accident.

## The restructured programme: the binary
<!-- bite: cac2988f-4f17-4b92-b070-2191383fc754 -->

Step 2 — create `cmd/menu/main.go`. It is a complete `package main` file *inside this module*: on its own, outside the module, it cannot compile, because its import `menu/internal/menu` resolves only through the module's `go.mod`. Assemble both files inside the module (with its `go.mod` at the root) and the run in step $3$'s section shows it working:

```go
package main

import (
	"context"
	"fmt"
	"net/http"
	"net/http/httptest"
	"time"

	"menu/internal/menu"
)

func main() {
	shop := &menu.Menu{Items: []menu.Item{
		{Name: "jollof", PriceCents: 3000},
		{Name: "rice", PriceCents: 2500},
		{Name: "beans", PriceCents: 1800},
	}}
	if _, err := shop.Find("semo"); err != nil {
		fmt.Println("error:", err)
		fmt.Println("status:", menu.StatusFor(err))
	}

	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	lines, err := menu.DiscountedReport(ctx, shop.Items)
	if err != nil {
		fmt.Println("report failed:", err)
	} else {
		for _, line := range lines {
			fmt.Println(line)
		}
	}

	names := menu.Map(shop.Items, func(it menu.Item) string { return it.Name })
	fmt.Println("names:", names)
	prices := menu.Map(shop.Items, func(it menu.Item) int { return it.PriceCents })
	fmt.Println("total cents:", menu.Sum(prices))

	rec := httptest.NewRecorder()
	req := httptest.NewRequest(http.MethodGet, "/dishes/jollof", nil)
	menu.NewMux(shop).ServeHTTP(rec, req)
	fmt.Printf("handler: status=%d body=%s", rec.Code, rec.Body.String())
}
```

The thinness is the point of `cmd/`: construct the menu, call the library, print. A second binary tomorrow — a worker, a seeder — gets its own `cmd/<name>/main.go` and shares everything under `internal/` without touching this file.

## The restructured programme: tests move with the package
<!-- bite: 4aae9ad9-614d-4143-802b-f8f251078e1c -->

Step 3 — move `main_test.go`, `bench_test.go` and `fuzz_test.go` into `internal/menu/`, rename their package clause from `main` to `menu`, and capitalise the three renamed calls (`StatusFor`, `DiscountedReport`, `NewMux`). Nothing else in the test bodies changes; the first test's new head shows the whole transformation:

```go
package menu

func TestFind(t *testing.T) {
	tests := []struct {
		name    string
		lookup  string
		want    Item
		wantErr bool
	}{
		{"found", "jollof", Item{Name: "jollof", PriceCents: 3000}, false},
		{"missing", "semo", Item{}, true},
	}
	// the t.Run loop from lesson 11 follows unchanged
}
```

## The restructured programme: the recorded run
<!-- bite: 742ecd4b-6c6d-420f-b185-45952c2a0047 -->

That head is a **fragment** of the moved file — the loop and the remaining tests are [[languages/02-go/11-testing-and-benchmarking|lesson 11]]'s file verbatim apart from the package clause and the three capitalised names, and the moved module was run whole. From the module root (the folder holding `go.mod`), `go list ./...`, `go test ./...` and `go run ./cmd/menu` printed, trimmed to their identifying lines:

```text
menu/cmd/menu
menu/internal/menu
ok  	menu/internal/menu	0.005s
...
handler: status=200 body={"name":"jollof","price_cents":3000}
```

That is `go list ./...` naming the two packages, `go test ./...` passing them, vet clean, and `go run ./cmd/menu` printing the identical lines the flat programme printed — the restructure changed where code lives and what must be exported, and nothing the programme does.

**Done when** `go list ./...` from the module root names `menu/cmd/menu` and `menu/internal/menu`, `go test ./...` passes with the tests in their new package, and `go run ./cmd/menu` prints the [[languages/02-go/11-testing-and-benchmarking|lesson 11]] lines unchanged.

## Workspaces
<!-- bite: 10c48d28-9ac7-4322-9fe4-e22379988001 -->

For working on several modules at once without publishing:

```bash
go work init ./service ./sharedlib
go work use ./another
```

`go.work` overrides module resolution locally. **Don't commit it** — it's a developer-machine file, and committing it breaks CI in confusing ways. The alternative it replaced was a `replace` directive in `go.mod`, which people forgot to remove before merging.

The workspace half of that was run in preparation, in a scratch folder holding the restructured module: `go work init ./menu` wrote a `go.work` recording the toolchain's version line (the same recorded-example caveat as the `go.mod` line above) and a `use ./menu` entry, and `go run ./menu/cmd/menu` from the workspace root printed the programme's lines through the workspace. The `use` command's multi-module form above stays a fragment for the second module this lesson does not have.

## Publishing
<!-- bite: 2c247e26-2df9-4909-9e96-d70443c3e20b -->

There's no publish step. Tag the repo and it's released:

```bash
git tag v1.0.0
git push origin v1.0.0
```

The proxy picks it up on first request. For v2+, remember the module path has to gain `/v2` — either in a subdirectory or on a branch.

That's the whole distribution model: a git tag. See [[git/16-tags-and-versioning-2|Tags and Versioning 2]] for what those tags should mean.

The tag block is a **fragment** — a reader's own repository commands to run at release time, not executed here; the menu thread's module is named `menu` without a repository path, so there is nothing to tag in this lesson, and no release is claimed.

## The Go in this lesson
<!-- bite: 9e5f2707-0b23-4e8e-8819-028d7bdf90eb -->

1. **`go.mod` and `go.sum`**: Module path and version pins in `go.mod`, checksums in `go.sum`, both committed; `go mod tidy` keeps the requirement list honest by adding what is imported and dropping what is not.
2. **Minimal version selection**: The selected version is the lowest satisfying every requirement — computed requirement by requirement, never the newest available — which is what makes builds reproducible without a lockfile.
3. **Semantic import versioning**: Majors at $2$ and above live in the path (`/v5`), so incompatible majors coexist as distinct modules; the path change on a major release is the accepted cost.
## The Go in this lesson: continued
<!-- bite: 48775bd4-1ae3-4c74-ae67-594ad1a1f2c1 -->

4. **Package rules**: A package is a directory, capitalisation is visibility, `internal/` is toolchain-enforced import privacy, `vendor/` is the offline fallback, and names stay short without repeating the package (`http.Server`).
5. **Layout**: Flat first; `cmd/<name>` only for multiple binaries; `internal/` by feature for the rest; `pkg/` a community convention the Go team does not endorse as official.
6. **Workspaces and publishing**: `go.work` for local multi-module work, kept uncommitted on the original advice; a git tag as the whole release mechanism, with `/v2` in the path when a major moves.

## Common pitfalls and traps
<!-- bite: 6ed58697-1da4-4bff-8b05-fddec5ae9d6b -->

1. **Committing `go.mod` without `go.sum` (or the reverse).** Pins without checksums can be swapped silently; checksums without pins pin nothing. The pair travels together, tidied before the commit.
2. **Expecting the newest version to be selected.** Minimal version selection takes the lowest satisfying requirement — a dependency asking for $1.4.0$ does not drift to $1.9.0$ because it exists. Upgrades are requested, never ambient.
3. **Releasing a $v2$ without the `/v2` path.** The module path is the versioning mechanism; a breaking release under the old path breaks every consumer's build at once.
4. **Adopting the eleven-directory layout for a four-file service.** `golang-standards/project-layout` is not official, whatever its name suggests. Start flat and structure when flatness hurts.
## Common pitfalls and traps: continued
<!-- bite: dac9e8c8-b77b-4af9-b7f4-f7bbf8f6eab7 -->

5. **Naming a package `util` or `common`.** A package nobody can describe in one sentence becomes the dumping ground the compiler cannot save you from. Name it for its feature — `menu`, `order` — or dissolve it into the feature that uses it.
6. **Committing `go.work` or leaving a `replace` in `go.mod`.** Both are local overrides that CI then inherits; the workspace file is a developer-machine artefact, and the forgotten `replace` is the older form of the same accident.
7. **Organising by layer instead of by feature.** `internal/handlers/` plus `internal/services/` plus `internal/repositories/` means every feature scattered across three folders. `internal/user/` holding its handler, service and store together is the shape that keeps changes local.

## Check your understanding
<!-- bite: 3bca9c03-f0c9-4ae9-8d44-60183a870638 -->

Try each one before you open the answer.

1. <!-- q: mcq id="12100001" -->
   Your module requires `foo v1.2.0`; a dependency requires `foo v1.4.0`; `foo v1.9.0` exists. Which version does the build select?

   - [ ] `v1.9.0`, the newest available
   - [x] `v1.4.0`, the lowest version satisfying every requirement
   - [ ] `v1.2.0`, because the main module's requirement wins

   <details><summary>Answer</summary>

   `v1.4.0`. Minimal version selection takes the lowest version satisfying *all* requirements — the larger of the two minimums — and `v1.9.0` is selected by nothing, so it is built by nothing.

   </details>

2. <!-- q: exact id="12100002" answer="go.sum" -->
   Versions are pinned in `go.mod`, but cryptographic hashes of module contents live in a second committed file. Type its name.

   <details><summary>Answer</summary>

   `go.sum`. It is a checksum file, not a lockfile: it selects nothing, and instead makes a swapped dependency detectable against the public checksum database.

   </details>

3. <!-- q: exact id="12100003" answer="internal" -->
   A package under a directory named `internal` may be imported only by code rooted at its parent. Type the directory name that triggers the rule.

   <details><summary>Answer</summary>

   `internal`. The toolchain enforces it at import time — `menu/internal/menu` is visible inside the `menu` module and invisible to anyone importing that module from outside.

   </details>

4. <!-- q: mcq id="12100004" -->
   A library releases a breaking major version $2$ under its existing module path, with no suffix. What breaks, and what was the required shape?

   - [ ] Nothing; consumers recompile against the new API
   - [x] Consumers' builds break against an incompatible API at the same path; the path had to gain `/v2`
   - [ ] Only the library's own tests break

   <details><summary>Answer</summary>

   The consumers break. Semantic import versioning requires the major in the path precisely so the old and new majors remain distinct modules a single build can hold — the coexistence a migration needs.

   </details>

5. <!-- q: open id="12100005" -->
   A colleague scaffolds a new four-file service with `cmd/`, `pkg/`, `api/`, `configs/` and `build/` because a famous repository lists them. Name the two errors in the reasoning.

   <details><summary>Answer</summary>

   Model answer: the repository is not official — the Go team has said so explicitly, misleading name notwithstanding — and the layout is sized for a large multi-binary estate, not four files. Start flat (`main.go`, `go.mod`, packages as they earn separation) and structure when the flatness hurts; `pkg/` in particular is a convention widely considered unnecessary.

   </details>

6. <!-- q: exact id="12100006" answer="2" -->
   After the restructure, `go list ./...` from the module root names the packages of the `menu` module. Type how many packages it names.

   <details><summary>Answer</summary>

   $2$ — `menu/cmd/menu` and `menu/internal/menu`, exactly the two lines the recorded run printed.

   </details>

## Check your understanding: worked problems
<!-- bite: 23184ae8-66f2-4c5f-bc66-c7eba26fccb6 -->

1. <!-- q: exact id="12100007" answer="1.7.0" -->
   Your module requires `foo v1.3.0`. Dependency A requires `foo v1.7.0`. Dependency B requires `foo v1.5.0`. Type the version minimal version selection builds.

   <details><summary>Answer</summary>

   $1.7.0$. Compare the minimums one at a time: $1.3.0$, then $1.7.0$ raises the floor to $1.7.0$, then $1.5.0$ is already satisfied by $1.7.0$ and changes nothing. The largest minimum wins; nothing newer is even consulted.

   </details>

2. <!-- q: exact id="12100008" answer="1.4.0" -->
   Requirements on `foo` across the graph are $1.2.0$, $1.4.0$ and $1.3.0$ (no requirement names anything newer). Type the selected version.

   <details><summary>Answer</summary>

   $1.4.0$. The minimum satisfying the $1.4.0$ requirement is $1.4.0$ itself, and it also satisfies the other two, so it is the lowest version satisfying every requirement at once.

   </details>

3. <!-- q: exact id="12100009" answer="/v2" -->
   A module's next major release is $v2$. Type the path suffix its module path must gain.

   <details><summary>Answer</summary>

   `/v2`. Semantic import versioning puts every major from $2$ upward in the path — `/v5` in the lesson's chi example — so the majors coexist as distinct modules.

   </details>

4. <!-- q: open id="12100010" -->
   Classify each layout proposal for the menu programme — sound, or the named trap — and defend one: (a) `cmd/menu/main.go` plus `internal/menu` for the library; (b) a top-level `pkg/` holding everything importable; (c) `internal/handlers/`, `internal/services/` and `internal/repositories/` split by layer; (d) `internal/util/` for shared helpers of no decided purpose.

   <details><summary>Answer</summary>

   Model answer: (a) is the restructured shape this lesson ran — one binary in `cmd/`, features under `internal/`. (b) is the unofficial convention: importable code belongs at the top level or under `internal/`, and `pkg/` adds a directory without adding a rule. (c) scatters every feature across three folders; organise by feature instead. (d) is the design smell named in the package rules: a package nobody can describe in one sentence.

   </details>

## Practice — independent task
<!-- bite: 73a6940e-8c6c-4737-90f9-57e6cebb7f35 -->

In `menu/` and a scratch copy of it:

1. In the restructured module, predict — in a comment in `cmd/menu/main.go` — the exact two lines `go list ./...` prints from the module root, then run it and compare. Then try, in the scratch copy only, importing `menu/internal/menu` from a new throwaway module folder beside it, predict the import error, run, and record the real message beside the prediction before deleting the throwaway.
2. Add a second requirement story on paper, in a comment at the top of `internal/menu/menu.go`: three invented requirements on one dependency with versions of your choosing. Work the selection out one requirement at a time in the comment, ending with the version minimal version selection builds, and state in one sentence why no lockfile is needed to reproduce it.
## Practice: flatten it back
<!-- bite: 14ad1721-8892-45b6-8459-3ebe5ef96ba2 -->

3. In the scratch copy, flatten it back: predict in a comment which files move and which names lose their capitals, do the move, and confirm `go test ./...` and `go run .` still pass — then discard the scratch copy and say, in one sentence in the real module, which shape you would actually ship for a programme this size and why.

**Done when** your predicted `go list` lines and your recorded internal-import error match the real ones, your worked selection names the lowest-satisfying version with each comparison shown, and your flatten-and-restore round trip ends with the real module passing its tests in the shape you defended.

## Your project so far
<!-- bite: c998e01f-5434-4772-b0e5-57355c25fc16 -->

```text
menu/
├── go.mod                  ← lesson 01: module menu; read properly in this lesson
├── cmd/
│   └── menu/
│       └── main.go         ← restructured: the thin binary, construct and print
└── internal/
    └── menu/
        ├── menu.go         ← restructured: types, handler builder, parser, generics, all exported for cmd
        ├── main_test.go    ← moved from lesson 11: package menu, three names capitalised
        ├── bench_test.go   ← moved from lesson 11: allocation benchmarks travel with the package
        └── fuzz_test.go    ← moved from lesson 11: round-trip fuzz target travels with the package
menu-experiments/
├── zero_check.go           ← lesson 02 worked example 1: zero values, buffer and mutex
├── string_bytes.go         ← lesson 02 worked example 2: bytes versus runes
├── divide_check.go         ← lesson 02 worked example 3: multiple returns and discard
├── named_return_check.go   ← lesson 02 worked example 4: named return catching a panic
├── defer_check.go          ← lesson 02 worked example 5: LIFO defer trace
├── slice_growth.go         ← lesson 03 worked example 1: append growth measured
├── slice_alias.go          ← lesson 03 worked example 2: aliasing trap and defences
├── maps_check.go           ← lesson 03 worked example 3: comma-ok and sorted keys
└── structs_check.go        ← lesson 03 worked example 4: tags, embedding, sets
```

## Your project so far: methods, errors and concurrency
<!-- bite: f82ce714-5a90-4794-bb4c-524718b0f26f -->

```text
menu-experiments/
├── receivers_check.go      ← lesson 04 worked example 1: receivers and Celsius
├── interfaces_check.go     ← lesson 04 worked example 2: satisfaction, io.Copy, assertions
├── consumer_check.go       ← lesson 04 worked example 3: consumer interface and fake
├── nil_trap_check.go       ← lesson 04 worked example 4: the typed-nil trap and fix
├── errors_wrap_check.go    ← lesson 05 worked example 1: the wrapping chain, Is versus ==
├── errors_typed_check.go   ← lesson 05 worked example 2: As through a custom Unwrap type
├── status_check.go         ← lesson 05 worked example 3: one function, four statuses
├── recover_check.go        ← lesson 05 worked example 4: Recoverer around a panicking handler, via httptest
├── goroutine_check.go      ← lesson 06 worked example 1: a goroutine hands a message over an unbuffered channel
├── channel_check.go        ← lesson 06 worked example 2: buffered send, close, range, drained receive
├── select_check.go         ← lesson 06 worked example 3: select timeouts and the random ready pick
├── deadlock_check.go       ← lesson 06 worked example 4: the all-asleep deadlock, crashes on purpose
└── panic_goroutine_check.go ← lesson 06 worked example 5: a worker panic the parent cannot recover
```

## Your project so far: pools to the standard library
<!-- bite: d5982b0e-7429-4995-a7b7-bf087397aef4 -->

```text
menu-experiments/
├── sync_check.go           ← lesson 07 worked example 1: mutex, atomic, Once and WaitGroup counted under -race
├── worker_pool_check.go    ← lesson 07 worked example 2: three workers, six jobs, buffered results, sorted out
├── pipeline_check.go       ← lesson 07 worked example 3: gen into sq into sq, closure propagating
├── fanin_check.go          ← lesson 07 worked example 4: three sources merged by a coordinator-closed channel
├── race_check.go           ← lesson 07 worked example 5: the unsynchronised counter the detector catches
├── race_fixed_check.go     ← lesson 07 worked example 5: the same counter behind a mutex, detector silent
```

## Your project so far: context, generics and the standard library
<!-- bite: b29598e9-3e58-49a5-bf15-2048b5503047 -->

```text
menu-experiments/
├── cancel_check.go         ← lesson 08 worked example 1: a ticking worker stopped by cancel
├── timeout_check.go        ← lesson 08 worked example 2: work beating and missing its deadline
├── propagation_check.go    ← lesson 08 worked example 3: one subtree cancelled, the rest untouched
├── value_check.go          ← lesson 08 worked example 4: typed key, bare-string clobber, request context
├── sum_check.go            ← lesson 09 worked example 1: Number constraint, tilde admitting Cents
├── map_filter_check.go     ← lesson 09 worked example 2: Map changing type, Filter keeping it
├── stack_check.go          ← lesson 09 worked example 3: generic stack, empty pop by zero value
├── slices_check.go         ← lesson 09 worked example 4: slices and maps generics over menu data
├── io_check.go             ← lesson 10 worked example 1: LimitReader, TeeReader, MultiWriter
├── json_check.go           ← lesson 10 worked example 2: exported fields, lenient versus strict decode
├── http_check.go           ← lesson 10 worked example 3: loopback server, timed client, middleware
└── time_slog_check.go      ← lesson 10 worked example 4: reference layout, slog JSON, builder text
```


## Tradeoffs, limits and extensions
<!-- bite: 29649a23-e2eb-4954-bc13-3ab70fabf388 -->

The module system trades the familiar lockfile for a rule: versions are pinned in `go.mod`, verified by `go.sum`, and *selected* by minimal version selection rather than by freshness — reproducible builds without a lockfile, at the price of upgrades never arriving uninvited and of major releases carrying their version in the path where every consumer must sweep it through their imports. The layout trade is the mirror image: flat is honest for small programmes and `cmd/` plus `internal/` is honest for programmes with a binary and a library hiding inside one `main`, but every directory adopted before its pain arrives is a directory a reader must walk past to recognise the programme. `pkg/` sits outside the official story entirely — a community convention that adds folders without adding rules, which is why the agreed shape in this lesson keeps importable code at the top level or behind `internal/`, where the compiler enforces the boundary instead of the folder name merely suggesting it. Extensions past this boundary — workspaces for several modules at once, vendoring for air-gapped builds, registries and proxies beyond the default — are named where they belong in the sections above, each with its trigger stated, so none of them needs adopting before its trigger fires.

## Before moving on
<!-- bite: 49020889-a239-4d53-adc6-628bcd192dca -->

The menu programme now has an identity a stranger can build against: a declared module, a version rule whose outcomes can be computed on paper, and a layout whose import boundary the compiler enforces — binary in `cmd/menu`, features in `internal/menu`, tests travelling with the package they check. What it has never had measured is its cost: which of its shapes allocates, which escapes to the heap, and where its goroutines actually spend their time. The last lesson of the subject turns the benchmarks of [[languages/02-go/11-testing-and-benchmarking|lesson 11]] loose on the runtime itself.

**Next:** [[languages/02-go/13-performance-and-runtime|13 — Performance and the Runtime]]. The G-M-P scheduler, escape analysis read from real compiler output, the garbage collector's knobs, and pprof over this same restructured programme.

## Related
<!-- bite: facd4b13-8bd6-48a1-aae5-a4e5cd2679ce -->

- [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature]] — the argument, in general
- [[git/16-tags-and-versioning-2|Tags and Versioning 2]] — SemVer, which Go enforces structurally
- [[devops/05-ci-cd/13-pipeline-security|Securing the Pipeline]] — the checksum database in context
- [[languages/01-java/03-tooling/01-build-tools|Java: Build Tools]] — Maven/Gradle, for contrast
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 7bede6e4-0e6b-4a7a-bde3-5adc90c33adb -->

- **Run-verified:** the restructured module printed here was assembled exactly as shown (the two files above, the moved test files with only the package clause and three capitalised names changed, and a `go.mod` from `go mod init menu`) and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only — `go mod tidy` leaving the recorded two-line `go.mod` (`module menu`, `go 1.26.10`) untouched; `go list ./...` printing `menu/cmd/menu` and `menu/internal/menu`; `go vet ./...` clean; `go test ./...` passing with `menu/internal/menu` ok and the command package holding no test files; `go run ./cmd/menu` printing the identical lines to the flat programme. The flat module's inspected forms were also run: `go list ./...` printing `menu`, and `go mod graph` printing the two recorded edges quoted in the lesson. A scratch workspace was run as described: `go work init ./menu` wrote the `use ./menu` file and `go run ./menu/cmd/menu` from the workspace root printed the programme's lines. The Practice task's outside-import check was also run in scratch: a throwaway module importing `menu/internal/menu` through a local `replace` was rejected with `use of internal package menu/internal/menu not allowed`, the toolchain enforcing the `internal/` rule the lesson describes.
- Stated, not exercised: every network-facing command in the Modules fragment (`go get` forms, `go mod download`, `go mod why`, the multi-module `go work use`, `go mod vendor`), because the menu thread downloads nothing; and the publishing tag block (a reader's repository commands, nothing tagged here). The `go 1.26.10` version line appears only inside labelled recorded examples of `go mod init` and `go mod graph` output, never as a pinned requirement. The eleven-directory count for the unofficial layout restates the original lesson's characterisation, offered as argument rather than measurement.
- **Level:** Intermediate. **Covers:** `go.mod`, the versioning rules that are stricter than npm's, and the layout argument you should know before someone tells you to use `pkg/`, worked by restructuring the menu programme itself. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.


