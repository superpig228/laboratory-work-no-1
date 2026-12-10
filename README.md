# DevDiary 📔

**DevDiary** is a fictional console app for keeping a developer's notes. It stores entries in Markdown, supports tags, and can search note text.

![Status](https://img.shields.io/badge/status-learning-blue)
![Version](https://img.shields.io/badge/version-1.0.0-green)

## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Example Note](#example-note)
- [Architecture](#architecture)
- [Roadmap](#roadmap)
- [License](#license)

## Features

- Create notes with a title and text.
- Store notes in Markdown format.
- Add tags to notes.
- Search notes by words.
- View the list of saved notes.

![DevDiary illustration](https://placehold.co/800x240?text=DevDiary)

## Installation

1. Install Python 3.10 or newer.
2. Download or clone the project.
3. Open the project folder.
4. Start the fictional app from the command line.

```bash
git clone https://github.com/USERNAME/devdiary.git
cd devdiary
python devdiary.py
```

## Usage

Example commands the fictional app could support:

```text
devdiary add "Project idea" --tag python
devdiary list
devdiary search "python"
```

| Command | Description |
| --- | --- |
| `add` | Create a note |
| `list` | Show saved notes |
| `search` | Search by text or tag |

## Example Note

```json
{
  "title": "Python lists",
  "text": "A list stores several values in one object.",
  "tags": ["python", "basics"],
  "created_at": "2026-12-08"
}
```

## Architecture

> The app receives a command, processes it, and saves or finds a note.
>
> For example, `search` sends a request to the search module.

```text
User command -> Command processing -> Notes file
```

## Roadmap

- [x] Describe the project.
- [x] Add command and note examples.
- [ ] Save notes to files.
- [ ] Add editing and deleting.
- [ ] Add note export.

## License

This educational project uses the [MIT License](https://opensource.org/license/mit/).

---