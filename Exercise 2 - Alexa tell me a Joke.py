import tkinter as tk  #importing tkinter for GUI creation
import random  #importing random module to pick jokes randomly
import pygame  #importing pygame for playing sounds

#initializing pygame mixer for sound playback
pygame.mixer.init()

#function to load jokes from a file
def load_jokes(file_path):
    with open(file_path, 'r') as f:  #open the joke file in read mode
        return [line.strip() for line in f.readlines()]  #return jokes as a list, removing extra spaces

#function to pick a random joke from the list
def get_random_joke(jokes):
    return random.choice(jokes)  #pick and return a random joke from the list

#function to display the punchline when a key is pressed and play the sound
def show_punchline(joke, punchline_label):
    punchline = joke.split('?')[1]  #split joke at '?' to get the punchline
    punchline_label.config(text=f"{punchline}")  #update the punchline label with the joke's punchline
    
    #play the laughing sound from a file
    pygame.mixer.music.load("laughing_sound.mp3")  #load the laughing sound file
    pygame.mixer.music.play()  #play the sound

#function to generate and display a new joke
def new_joke(jokes, joke_label, punchline_label):
    joke = get_random_joke(jokes)  #get a random joke
    setup = joke.split('?')[0] + '?'  #extract the setup part (before the '?')
    joke_label.config(text=f"{setup}")  #update the joke label with the joke's setup
    punchline_label.config(text="")  #clear the punchline initially

    #return the full joke for later use
    return joke

#function to set up the GUI
def create_gui():
    window = tk.Tk()  #create the main window
    window.title("Joke Teller")  #set the title of the window

    #set window background color and size
    window.config(bg="#FFEB3B")  #yellow background for a cheerful look
    window.geometry("500x300")  #set the window size to 500x300 pixels
    window.resizable(False, False)  #prevent resizing the window

    #load jokes from the file
    jokes = load_jokes('randomJokes.txt')  #change this to the path where your jokes file is

    #create a frame inside the window to contain the widgets
    frame = tk.Frame(window, bg="#FFEB3B")
    frame.pack(expand=True)  #pack the frame and make it expand to fit the window

    #setup label to display the setup of the joke
    joke_label = tk.Label(frame, text="", font=("Comic Sans MS", 14, 'bold'), fg="blue", bg="#FFEB3B", wraplength=350)
    joke_label.grid(row=0, column=0, padx=10, pady=(20, 5))  #position it in grid layout

    #punchline label to display the punchline after a key is pressed
    punchline_label = tk.Label(frame, text="", font=("Comic Sans MS", 14, 'italic'), fg="green", bg="#FFEB3B", wraplength=350)
    punchline_label.grid(row=1, column=0, padx=10, pady=5)  #position it below the setup label

    #button for new joke with a fun design
    joke_button = tk.Button(frame, text="Alexa tell me a Joke", command=lambda: set_joke(new_joke(jokes, joke_label, punchline_label)), font=("Comic Sans MS", 14), bg="orange", fg="white", relief="raised")
    joke_button.grid(row=2, column=0, pady=(5, 10))  #reduced padding below button

    #quit button to close the application
    quit_button = tk.Button(frame, text="Quit", command=window.destroy, font=("Comic Sans MS", 14), bg="red", fg="white", relief="raised")
    quit_button.grid(row=3, column=0, pady=(10, 20))  #adjusted padding for the quit button

    #key press event to reveal punchline when any key is pressed
    def key_press(event):
        show_punchline(current_joke, punchline_label)  #call function to show the punchline

    window.bind("<KeyPress>", key_press)  #bind the key press event to the window

    #function to update the joke when the "Alexa tell me a Joke" button is clicked
    def set_joke(joke):
        nonlocal current_joke
        current_joke = joke  #update the current joke

    #don't display a joke initially
    current_joke = None

    window.mainloop()  #start the main event loop of the window

#run the program
create_gui()
