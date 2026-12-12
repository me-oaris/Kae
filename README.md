# Kae

Ever felt bored typing same stuff again and again?
Introducing **Kae**, a tool designed to make this process very fast and efficient.

Imagine having to type your long ahh name everytime, instead just typing `!name` and having it appear.
**Kae** does that exact thing, its a text expander written in python.

<img src="assets/kaeScreen.png" alr="Kae Screen">

# How to use

After saving a trigger, just type like you normally would and press any special keys like space, enter, tab and see it automatically expands.
Heres a showcase video

<video width="400" controls>
<source src="assets/showcase.mp4" type="video/mp4">
</video>

# Features

- Auto synchronization to new triggers
- Local triggers storage
- Modularized systems
- Extremely efficient
- Tray mode supported
- Simple and Clean UI

# Project Structure

```
Kae/
├── assets/  
│   ├── filledLogo.png   
│   ├── kaeScreen.png       
│   └── outLineLogo.png             
├── modules/
│   ├── __init__.py
│   └── manager.py  # All modularized functions
├── kae.py          # Main Listener script, contains GUI too
├── triggers.json   # Contains triggers, stored in json        
└── README.md       # Documentation
```

# Installation and QuickStart

1. Clone Repository

```
git clone https://github.com/me-oaris/Kae
cd Kae
```

2. Install Dependencies

```
pip install PyQt6 pynput
```

3. Start the GUI

```
python kae.py
```