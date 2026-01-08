# 🔤 Word Search Deluxe — Pygame Edition

A beautiful, feature-rich, and modern take on the classic word search game — built with Python and Pygame.  
Find words, race against the clock, use hints, and enjoy animated effects in a stylish dark theme!


## 🎮 Features

- **Modern Dark Theme:** Visually appealing interface with carefully chosen colors for an immersive experience.
- **Animated Menu & Visual Effects:** Enjoy animated menu letters and explosion-like particles when you discover each word!
- **Adaptive Grid & Multi-Level Play:** Challenge yourself through **50 unique levels** with increasing difficulty.
- **Smart Hints:** Run out of time? Use limited hints to reveal key letters and keep progressing.
- **Interactive UI:** Hover highlights, smooth pause/play/restart, and instant feedback.
- **Game History:** Track your top scores and recent sessions (stored locally).
- **Full-Screen Experience:** Automatically adapts to your screen for maximum comfort.
- **Broad Word Variety:** Hundreds of diverse words covering science, space, adventure, and more.
- **Performance Optimized:** Handles fast redraws, effects, and input gracefully.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.7+
- [Pygame](https://www.pygame.org/download.shtml) (install with `pip install pygame`)

### Running the Game

```bash
python word_search.py
```

_(Use `ESC` to exit anytime)_

---

## 🕹️ How to Play

1. **Start Game:** Click `Start Game` in the menu.
2. **Find Words:** Click and drag to select words hidden in all directions.
3. **Hints:** Click the 💡 button (or use the hint counter) if you get stuck.
4. **Pause/Resume:** Hit `Pause` (or press `P`) to take a break; `Restart` starts the current level over.
5. **Advance:** Find all 10 words per level to unlock the next challenge.
6. **Score:** Longer words and quicker completions rack up higher scores!
7. **Exit:** Click the `Exit` button or press `ESC`.

---

## 📝 Features in Detail

- **Particle FX:** Each time you find a word, a colorful burst animates on the grid for added satisfaction.
- **Dynamic Hints:** Clearly highlights a cell of an unfound word. Limited hints per level.
- **Animated Menu:** 3D floating word letters greet you on the home screen.
- **Session History:** The last five high scores are saved (in `game_history.json`).
- **Strikethrough for Found Words:** Visually track your progress as you solve.
- **Pause, Restart, and Smart Exit:** Seamless control over your puzzle solving.

-

## 🛠️ Customization

- **Edit the master word list** in `MASTER_WORD_LIST` for theme variations.
- Change **level count, grid size, or time limits** at the top of `word_search.py`.

---

## ❤️ Credits

- Built by [dj0707](https://github.com/dj0707)
- Powered by [Pygame](https://www.pygame.org)

---

## 📄 License

This project is open-source under the [MIT License](LICENSE).

---

> _“Code is like humor. When you have to explain it, it’s bad.” – Cory House_

Enjoy finding words!
