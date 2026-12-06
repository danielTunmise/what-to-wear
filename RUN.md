# How to use it

First, once: install the free add-ons it uses:

    python -m pip install -r requirements.txt

    python app.py

Starts the website; then open http://localhost:5000 in your browser.

## Connecting the real outside services

Without this it uses safe stand-ins (for example, emails are saved to a folder instead of sent). To connect the real services: copy .env.example to a new file named .env in the same folder, and fill in each line; the note above each one says what it is for and where to get it free. Keep .env private: never share it or send it to anyone.

To check it still works after a change:

    python -m unittest discover -s . -p 'test*.py'
