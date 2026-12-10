---
subject_group: true
---

# desktop/frameworks/ — Ways of Building a Desktop App

**Same convention as [[backend/frameworks/index|backend/frameworks/]]:** the concepts live in [[desktop/01-what-desktop-development-is|the course note]]; this is "how *this* stack does it."

**Not numbered** — there's no reading order. Pick the one you're using.

## The map

| Framework | Language | Approach | Binary size | Status |
|---|---|---|---|---|
| **[[desktop/frameworks/tauri/index\|Tauri]]** | **Rust** + any web frontend | OS webview | **~5–15 MB** | 29 lessons planned |
| **[[desktop/frameworks/electron/index\|Electron]]** | **JS/TS** + Node | Bundled Chromium | ~120–200 MB | 29 lessons planned |
| **[[desktop/frameworks/qt/index\|Qt]]** | **C++** or Python (PySide/PyQt) | Native widgets | ~15–40 MB | 29 lessons planned |
| **[[desktop/frameworks/dotnet/index\|.NET]]** | **C#** | Native (WinUI/MAUI/Avalonia) | ~20–80 MB | 29 lessons planned |
| **[[desktop/frameworks/native/index\|Native]]** | Swift / C# / C++ | Platform SDKs | Smallest | 29 lessons planned |

**Planned means planned:** each framework is now a subject with 29 lessons set up as Coming soon (2026-12-10), and its index keeps the shape and the things worth knowing. The vault's convention is to say so rather than imply depth that isn't there.

## The axis they differ on

Exactly one thing, and everything else follows from it: **where the UI is rendered.**

- **Web renderer** (Electron, Tauri) → you get CSS, the web ecosystem, and identical rendering everywhere. You pay in memory, and in a look that isn't native unless you work at it
- **Native widgets** (Qt, WinUI, SwiftUI) → you get the platform's real controls, accessibility and feel for free. You pay in a smaller ecosystem and per-platform quirks
- **Custom-drawn** (Avalonia, Flutter, game engines) → identical everywhere, native to nothing, and accessibility is your problem

**The accessibility point is underrated.** Native widgets are read correctly by screen readers because the OS knows what they are. Custom-drawn UIs must implement accessibility explicitly, and most don't.

## The same concepts, per stack

| Concept | Electron | Tauri | Qt | .NET |
|---|---|---|---|---|
| **UI layer** | Chromium | OS webview | QtWidgets / QML | XAML |
| **Logic layer** | Node (main process) | **Rust** | C++ / Python | C# |
| **UI ↔ logic** | IPC (`ipcRenderer`) | `invoke` → `#[command]` | signals & slots | data binding |
| **Packaging** | electron-builder | `tauri build` | CQtDeployer | `dotnet publish` |
| **Auto-update** | electron-updater | built-in updater | roll your own | Squirrel / MSIX |

**Note the shared shape: a UI process and a logic process, talking over IPC.** Electron's main/renderer split and Tauri's Rust/webview split are the same architecture, and it exists for the same reason as a [[backend/index|client and server]] — the UI must not be able to compromise the privileged side.

**That's also the security model.** In Electron, `nodeIntegration: false` and `contextIsolation: true` are non-negotiable — the renderer displays untrusted content and must not have filesystem access. Tauri enforces the equivalent by construction: the frontend can only call commands you explicitly expose → [[cybersecurity/04-web-security/index|web security]].

## How to add a framework here

Same rule as backend:
- Which rendering approach, and what it implies
- How it names the concepts above
- Its idioms and gotchas
- What it does badly, honestly

**Don't restate [[frontend/index|frontend]] or [[backend/index|backend]].**

## Related
- [[desktop/index|desktop/]] — the domain index
- [[backend/frameworks/index|backend/frameworks/]] — the convention this copies
