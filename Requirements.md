# Duplicate Finder Software Definition

## Background
An app to find duplicate files and folders across multiple drives and backups, enabling the user to identify and clean up redundant data. The app must handle 100K+ files across multiple locations: local drives (e.g. C:/), external backup drives, local cloud-synced folders (e.g. OneDrive on-demand folder where files appear as 0-byte placeholders).

---

## Tabs / Modes

### 1. Folders Compare
Compare entire folders across selected locations and find folders that are identical or partially identical in content.

- Show folder pairs with a % match score (content-based)
- Allow user to set a minimum similarity threshold to filter results
- Expandable rows showing which files match, which differ
- Actions: open folder in Explorer, open parent folder in Explorer

### 2. File Compare
Find duplicate files across selected locations.

- Group duplicate files into sets (2 or more files with identical content)
- Show per file: filename, size, date modified, full path
- Actions: open file, open containing folder in Explorer, open parent folder of containing folder in Explorer (for each of the duplicate files)
- No deletion or moving — view/navigate only

### 3. Photos Compare
Find duplicate and similar photos across selected locations. Sub-modes selectable within the tab:

| Sub-mode | Description |
|---|---|
| Exact duplicate | Same filename + metadata + content |
| Same content | Same photo content, different name or metadata |
| Resized version | Same photo but at lower resolution (e.g. WhatsApp compression) |
| Same album | Folders sharing a significant percentage of the same photos; show diff |
| Similar clusters | Groups of visually similar photos (e.g. burst shots of same scene) |

- Results shown as thumbnail grids grouped by duplicate/similar set
- Clicking a pair opens a side-by-side viewer with metadata diff
- Similarity detection uses perceptual hashing (pHash) — fast, no GPU required
- Actions: open photo, open containing folder, open parent folder

### 4. OneDrive Compare
Compare local files and folders against an OneDrive backup folder where files are stored as 0-byte placeholders (OneDrive Files On-Demand). Covers both general files and photos.

Sub-modes:

| Sub-mode | Description |
|---|---|
| Only on OneDrive | Files/folders present in OneDrive but not found in the selected local folder(s) |
| Only local | Files/folders present locally but not found in OneDrive |
| In both (diff view) | Files present in both; highlights mismatches in size, date, or name |

- Comparison is metadata-based: filename, cloud-reported size, last modified date (no download required)
- Results clearly indicate OneDrive-side vs local-side
- Actions: open local file/folder, open local parent folder, open OneDrive folder in Explorer

---

## Scope Selection (Global)
- User can add multiple source locations: local drives, external drives, specific folders, OneDrive folder path
- Selections persist across tabs within a session
- Each tab has its own Scan button; scanning is per-tab

---

## UI
- Framework: PyQt6
- Layout: tabbed interface with the 4 tabs above
- Progress bar + status text during scanning (required for large scans)
- Results easy to navigate with clear grouping
- Every result row provides one-click access to: open file, open folder, open parent folder
- No file deletion or file moving from within the app

---

## Technical Notes
- Must handle 100K+ files efficiently; scanning should be non-blocking (background thread)
- OneDrive Files On-Demand placeholders: compare using Windows shell metadata (cloud size, date), not file content
- Photo similarity: perceptual hash (pHash/dHash) as the default method
- Folder comparison: hash-based content comparison, not name-based
