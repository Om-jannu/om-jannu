<p align="center">
  <a href="https://www.linkedin.com/in/om-jannu-60a004218/">LinkedIn</a> ·
  <a href="https://twitter.com/OmJannu">Twitter</a> ·
  <a href="https://www.instagram.com/om_j27/">Instagram</a> ·
  <a href="https://docs.google.com/forms/d/e/1FAIpQLSdMAJjhgMi3qW1TyZsGkBraJWrzD3laR3OBTGbZ4T7JOxySHQ/viewform">Contact</a>
</p>

<!-- HERO:START -->
```diff
diff --git a/idea.md b/om-jannu.md
index 0000000..a1b2c3d 100644
@@ -1,2 +1,5 @@ about
- an idea in a notebook
- a stack I had to learn first
+ name:     Om Jannu
+ role:     Builder. Ideas to working software.
+ how:      AI-assisted, any stack
+ now:      SiteReel, CluedIn
+ open_to:  Open to collabs
@@ -2,0 +6,4 @@ projects
+ sitereel        building
+ create-fs-app   live
+ packurbag       live
+ tunwarden       live
\ No newline at end of file
```
<!-- HERO:END -->

<!-- ALERTS:START -->
> [!NOTE]
> Now building **SiteReel**, **CluedIn**.

> [!TIP]
> Open to collabs. Say hi through any link above.
<!-- ALERTS:END -->

<!-- GRAPH:START -->
```mermaid
gitGraph
   commit id: "idea"
   branch "sitereel"
   checkout "sitereel"
   commit id: "sitereel: building"
   checkout main
   branch "create-fs-app"
   checkout "create-fs-app"
   commit id: "create-fs-app: live"
   checkout main
   merge "create-fs-app" tag: "v3.2.0"
   branch "packurbag"
   checkout "packurbag"
   commit id: "packurbag: live"
   checkout main
   merge "packurbag" tag: "v1.3.0"
   branch "tunwarden"
   checkout "tunwarden"
   commit id: "tunwarden: live"
   checkout main
   merge "tunwarden" tag: "v0.1.0"
   commit id: "Open to collabs" tag: "now"
```
<!-- GRAPH:END -->

<!-- COMMITS:START -->
```console
$ git log --oneline
ddf9b87 packurbag: Release 1.3.0: document preview, lighter app, website redesign  (2d)
7811d56 packurbag: fix(android): use path="." in data extraction rules so release lint …  (3d)
d7cc2b8 create-fs-app: chore: cleanup and CI that runs only what changed  (3d)
15233ba create-fs-app: fix(templates): vitest 3.2 so npm 10 on Node 22 can install; app…  (3d)
# live · updated 2026-12-09 03:37 UTC
```
<!-- COMMITS:END -->

<!-- STAT:START -->
```console
$ git diff --stat HEAD@{30.days.ago}
 create-fs-app |  22219 ++++++++++++++++++++++++----
 blink         |  20570 ++++++++++++++++++++------
 packurbag     |  16297 +++++++++++++++++++--
 3 repos changed, 48,900 insertions(+), 10,186 deletions(-)
```
<!-- STAT:END -->

### Projects

<!-- PROJECTS:START -->
| Project | Status | What it does |
|---|---|---|
| sitereel (private) | building | Record your own website, edit it with zoom and spotlight effects, export an MP4 or GIF |
| [create-fs-app](https://github.com/Om-jannu/create-fs-app) | live | Full-stack TypeScript monorepo (frontend, backend, database) from one command |
| [packurbag](https://github.com/Om-jannu/packurbag) | live | Free, ad-free Android travel planner with encrypted travel documents |
| [tunwarden](https://github.com/Om-jannu/tunwarden) | live | Keeps SSH and cloud tunnels running and reconnects them |
<!-- PROJECTS:END -->

<details>
<summary>More recent repos (auto-updated)</summary>

<!-- REPOS:START -->
| Repo | What it does | Language | Last push |
|---|---|---|---|
| [blink](https://github.com/Om-jannu/blink) | A privacy-first, zero-knowledge file and text sharing application with burn-after-read functionality. | TypeScript | 2d ago |
| [packurbag](https://github.com/Om-jannu/packurbag) | Free, ad-free Android travel planner: trips, packing, budget, SOS, and travel documents encrypted on your… | Dart | 2d ago |
| [create-fs-app](https://github.com/Om-jannu/create-fs-app) | Create a full-stack TypeScript monorepo from one command: a frontend, a backend and a database, already… | TypeScript | 3d ago |
| [tunwarden](https://github.com/Om-jannu/tunwarden) | Keeps your SSH and cloud tunnels running. Starts them, checks they really listen, reconnects drops, and tells… | Rust | 10d ago |
<!-- REPOS:END -->

</details>
