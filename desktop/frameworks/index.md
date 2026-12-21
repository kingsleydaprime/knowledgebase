---
subject_group: true
---

# Desktop Frameworks

**A desktop framework is the set of tools and libraries you build a desktop app with; each one draws windows, reaches the operating system and packages the app in its own way.**

The concepts are taught in [[desktop/01-what-desktop-development-is|What Desktop Development Is]]; each framework page is how *that* stack does it. There is no reading order: pick the one you're using.

## What you'll be able to do

By the end of this section you will be able to:

- compare Tauri, Electron, Qt, .NET and native toolkits by language, rendering approach and binary size;
- choose a framework for a given app and team.

## The map

| Framework | Language | Approach | Binary size |
|---|---|---|---|
| **[[desktop/frameworks/tauri/index\|Tauri]]** | **Rust** + any web frontend | OS webview | **~5–15 MB** |
| **[[desktop/frameworks/electron/index\|Electron]]** | **JS/TS** + Node | Bundled Chromium | ~120–200 MB |
| **[[desktop/frameworks/qt/index\|Qt]]** | **C++** or Python (PySide/PyQt) | Native widgets | ~15–40 MB |
| **[[desktop/frameworks/dotnet/index\|.NET]]** | **C#** | Native (WinUI/MAUI/Avalonia) | ~20–80 MB |
| **[[desktop/frameworks/native/index\|Native]]** | Swift / C# / C++ | Platform SDKs | Smallest |

Each framework is a subject with 29 lessons, all still Coming soon.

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

## Related
- [[desktop/index|Desktop]] — the whole subject
- [[backend/frameworks/index|Backend frameworks]] — the same one-page-per-stack layout

## About this section

- **Level:** intermediate.
- **Sources:** each framework's official documentation.
- **Not covered yet:** every framework's 29 lessons are still Coming soon.
