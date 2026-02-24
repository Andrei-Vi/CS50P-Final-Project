import os
import json
import pygame
import tkinter as tk
from tkinter import messagebox,font as tkFont
import sys
from PIL import Image, ImageTk
from typing import Optional
import random


# Initialize global variables
FlCards="flashcards.json"  # Path to the flashcards JSON file
flashcards = {}  # Initialize flashcards as an empty dictionary
mistakes={} # Initialize mistakes as an empty dictionary
labels_to_resize = []  # List to hold labels for resizing
buttons_to_resize = []  # List to hold buttons for resizing

def load_color():
    """Function to load the background color from a JSON file."""
    if not os.path.exists("bg_color.json"):
        return "lightblue"  # Return default color if file does not exist

    try:
        with open("bg_color.json", "r") as f:
            data = json.load(f)  # Load the background color from a JSON file
            return data.get("bg_color", "lightblue")  # Return the color or default if not found
    except FileNotFoundError:
        messagebox.showerror("Error", "Background color file not found")
        return "lightblue"
    except json.JSONDecodeError:
        messagebox.showerror("Error", "Could not read background color file")
        return "lightblue"

bg_color = load_color()  # Load background color

try:
    pygame.mixer.init()
    pygame.init()
    audio=True
except pygame.error:
    print("Audio device not found. Running without sound.")
    audio=False


class MusicManager:
    def __init__(self, file: str | None):
        self.on = True
        self.available = False

        if not audio:
            return

        if file is None:
            messagebox.showerror("Error", f"Music file not found: {file!r}")
            return
        try:
            pygame.mixer.music.load(file)
            pygame.mixer.music.set_volume(0.04)
            pygame.mixer.music.play(-1)
            self.available = True  # Set available to True if music is loaded successfully
            self.on = True  # Initialize the music state to on
        except pygame.error as e:
            messagebox.showerror("Error", f"Could not load music file: {file!r}\n{e}")


    def toggle(self):
        if self.on:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()
        self.on = not self.on


def main():
    """Main function to run the application."""
    global root, music, music_button,flashcards,blank,audio, on_image, off_image, settings

    root=tk.Tk()  # Create the main Tkinter window
   

    blank= ImageTk.PhotoImage(Image.new("RGBA", (100,100)))
    on_image = safe_load_image("sound_on.png")
    off_image = safe_load_image("sound_off.png")
    settings = safe_load_image("settings.png", resize=(100,100))
    

    music = MusicManager("ncs.mp3")  # Load background music
    flashcards=load_flashcards()  # Load flashcards from the JSON file
    initiate()  # Call the initiate function to set up the GUI

    root.bind("<Configure>",lambda event: resize_widgets(event, buttons=buttons_to_resize, labels=labels_to_resize))
    root.protocol("WM_DELETE_WINDOW", on_close)  # Handle window close event
    root.update()  # Update the Tkinter window
    root.mainloop()

def safe_load_image(path, resize=None):
    """Function to safely load images"""
    if not os.path.isfile(path):
        messagebox.showerror("Error",f"Image not found: {path!r}, using blank")
        return blank
    try:
        img = Image.open(path)
        if resize:
            img = img.resize(resize, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(img)
    except OSError:
        messagebox.showerror("Error",f"Could not decode image: {path!r}, using blank")
        return blank

def safe_load_sound(path: str) -> Optional[pygame.mixer.Sound]:
    """Function to safely load sounds"""
    if not os.path.isfile(path):
        messagebox.showerror("Error",f"Sound not found: {path!r}")
        return None
    try:
        sound = pygame.mixer.Sound(path)
        return sound
    except pygame.error:
        messagebox.showerror("Error",f"Invalid sound file: {path!r}")
        return None


if audio:
    crrsound: Optional[pygame.mixer.Sound]= safe_load_sound("correct.wav")
    ch1 = pygame.mixer.Channel(1)
    ch1.set_volume(0.2)

    incrrsound: Optional[pygame.mixer.Sound]= safe_load_sound("wrong.wav")
    ch2 = pygame.mixer.Channel(2)
    ch2.set_volume(0.2)
else:
    crrsound=None
    incrrsound=None

def play_sound(ch:pygame.mixer.Channel, sound: Optional[pygame.mixer.Sound]):
    """Function to play a sound on a specific channel."""
    if audio and sound is not None:
        ch.play(sound)  # Play the sound on the specified channel

def on_close():
    """Function to handle window close event."""
    if messagebox.askyesno("Exit", "Do you want to save your flashcards before exiting?"):
        save_flashcards()  # Call function to save flashcards
    root.destroy()            # Close the Tkinter window
    sys.exit()


def load_flashcards():
    """Function to load flashcards from a JSON file."""
    if not os.path.exists(FlCards):
        return {}
    try:
        with open(FlCards, "r") as f:
            return json.load(f)  # Load flashcards from a JSON file
    except FileNotFoundError:
        messagebox.showerror("Error", "Flashcards file not found")
        return {}
    except json.JSONDecodeError:
        messagebox.showerror("Error", f"Could not read {FlCards} file")
        return {}


def save_flashcards():
    """Function to save flashcards to a JSON file."""
    global flashcards
    try:
        with open(FlCards, "w") as f:
            json.dump(flashcards, f,indent=2)  # Save flashcards to a JSON file
        print("Flashcards saved successfully.")
    except:
        messagebox.showerror("Error", "Could not save flashcards")

def save_color():
    """Function to save the background color to a JSON file."""
    global bg_color
    try:
        with open("bg_color.json", "w") as f:
            json.dump({"bg_color": bg_color}, f)  # Save the background color to a JSON file
    except:
        messagebox.showerror("Error", "Could not save background color")

def set_color(c, settings_win):
    """Set the global background color variable."""
    global bg_color, buttons_to_resize, labels_to_resize,color_row
    bg_color = c
    save_color()
    root.configure(bg=c)    # Update the background color of the main window
    settings_win.configure(bg=c) # Update the background color of the settings window
    color_row.configure(bg=c)  # Update the background color of the color row
    for btn in buttons_to_resize:
        try:
            btn.configure(activebackground=c)  # Update the background color of the buttons
        except Exception:
            pass
    for lbl in labels_to_resize:
        try:

            lbl.configure(bg=c)
        except Exception:
            pass


def initiate():
    """Function to initiate the application."""
    global buttons_to_resize, labels_to_resize, root,music_button,bg_color
    for widget in root.winfo_children():
        widget.destroy()
    buttons_to_resize = []
    labels_to_resize = []

    root.title("Flashcard App")
    root.geometry("1600x900")
    root.configure(bg=bg_color)
    root.resizable(True, True)


    label = tk.Label(root, text="Welcome to Learning Buddy!",bg=bg_color, font=("Arial", 40, "bold"))
    label.pack(pady=40)
    labels_to_resize.append(label)  # Add label to the list of labels to resize


    start_button = tk.Button(root, text="Start",width=7,height=2,bg="orange",activebackground=bg_color, font=("Arial", 50),command=start_window)
    start_button.pack(pady=(120,0),anchor="center")  # Place the start button in the center of the window
    buttons_to_resize.append(start_button)  # Add start button to the list of buttons to resize

    editcards_button = tk.Button(root, text="Edit\n Flashcards",justify="center",bg="orange",activebackground=bg_color, font=("Arial", 50),command=edit_window)
    editcards_button.pack(pady=10,anchor="center")  # Place the edit button in the center of the window
    buttons_to_resize.append(editcards_button)  # Add edit button to the list of buttons to resize

    music_button = tk.Button(root, image=on_image,bg="orange",activebackground=bg_color, command=toggle_music)
    music_button.image = on_image # type: ignore ; Keeping a reference to the image to prevent garbage collection
    music_button.place(relx=0.1,rely=0.8)

    settings_button = tk.Button(root, image=settings,bg="orange",activebackground=bg_color, command=settings_window)
    settings_button.image = off_image # type: ignore
    settings_button.place(relx=0.83,rely=0.8)

def toggle_music():
    """Function to toggle music button's image on and off."""
    global music_button, on_image, off_image

    if not getattr(music, "available", False):  # Check if music is not initialized
        messagebox.showinfo("Music", "Music is not available: file missing.")
    else:
        if music.on:  # Check if music is currently playing
            music_button.configure(image=off_image)
            music_button.image=off_image  #type: ignore
        else:
            music_button.configure(image=on_image)
            music_button.image=on_image #type: ignore
        music.toggle() # Toggle the music state


def settings_window():
    """Function to start the settings window of the application."""
    global bg_color,buttons_to_resize, labels_to_resize,color_row
    root.withdraw()

    settings_win = tk.Toplevel(root)  # Create a new top-level window
    settings_win.title("Settings")
    settings_win.geometry("1600x900")
    settings_win.configure(bg=bg_color)
    settings_win.resizable(True, True)  # Allow resizing of the window


    title = tk.Label(settings_win, text="Settings",bg=bg_color, font=("Arial", 40, "bold"), anchor="center")
    title.pack(pady=30)
    labels_to_resize.append(title)

    change = tk.Label(settings_win, text="Choose background color:",bg=bg_color, font=("Arial", 40, "bold"))
    change.pack(pady=(60,0))
    labels_to_resize.append(change)

    color_row = tk.Frame(settings_win, bg=bg_color)
    color_row.pack(pady=10)


    colors = ["lightblue","lightgreen","lightpink","powder blue","cornsilk","lavender","azure","alice blue"]  # List of colors to choose from  # Get the number of colors
    colors = [c for c in colors if c != bg_color]  # Exclude the current background color from the list
    for color in colors:
        color_button = tk.Button(color_row, bg=color, width=6,height=2, command=lambda c=color: set_color(c, settings_win))  # Create a button for each color
        buttons_to_resize.append(color_button)
        color_button.pack(side="left",padx=4,pady=0)


    mainmenu_button = tk.Button(settings_win, text="Main Menu",bg="orange",
                                activebackground=bg_color, font=("Arial", 50),
                                command=lambda: [settings_win.destroy(),root.deiconify()])  # Create a button to return to the main menu


    mainmenu_button.place(relx=0.1,rely=0.9, anchor="sw") # Place the main menu button in the settings window
    buttons_to_resize.append(mainmenu_button)


    settings_win.bind("<Configure>",
                   lambda event: resize_widgets(event, buttons=buttons_to_resize,labels=labels_to_resize))# Bind the resize event to the settings window

    settings_win.protocol("WM_DELETE_WINDOW", on_close)
    settings_win.update_idletasks()

def show_card_normal(number):
    """Function to show the flashcard."""
    global  frm, qnum, quest, ans_label, nextt, show, corrbtn ,incorrbtn,cards

    front,back = cards[number]  # Get the front and back of the flashcard

    qnum.config(text=f"Question #{number+1}")

    quest.config(text=front)  # Update the question label with the front of the flashcard

    ans_label.config(text="")  # Clear the answer label

    nextt.config(state="disabled")  # Disable the next button

    corrbtn.config(state="disabled")

    incorrbtn.config(state="disabled")
    incorrbtn.config(command=lambda buton=corrbtn, f=front,b=back,n=number,itself=incorrbtn  :(substract_score(),itself.config(state="disabled"),buton.config(state="disabled"),mistakes.__setitem__(f,[b,n]))) #Add functionality to the button

    show.config(command= lambda b=back, itself=show: (ans_label.config(text="A:"),ans_label.config(text=b),corrbtn.config(state="normal",bg="green"),incorrbtn.config(state="normal",bg="red"), itself.config(state="disabled")))  # Make the show button disable itself after press

def show_card_mist(misscardnumber):
    """Function to show the flashcard in the mistakes window."""
    global frame, qnum, quest, answer_label, nextt,miss

    front, back,_ = miss[misscardnumber]

    qnum.config(text=f"Mistake #{misscardnumber+2}")

    quest.config(text=front)

    answer_label.config(text=back)  # Set the answer label's text to back

    nextt.config(state="normal")  # Enable the next button

def show_next_normal():
    """Function to show the next flashcard."""
    global number,frm,show,cards
    if number < len(cards):
        show_card_normal(number)  # Show the next flashcard
        number += 1
    else:
        end_screen(frm)

def show_next_mistake():
    """Function to show the next mistake in the mistakes window."""
    global frame,misscardnumber,qnum,mainmenu_button_mist
    if misscardnumber < len(miss)-1:
        show_card_mist(misscardnumber)
        misscardnumber += 1

    else:
        frame.destroy()  # Erases everything on the screen if there are no more mistakes
        qnum.config(text="No more mistakes!",font=("Arial",40),anchor="center")  # Show a message when there are no more mistakes
        qnum.pack(pady=50)  # Move the qnum lower in the frame
        mainmenu_button_mist.pack_forget()  # Hide the main menu button
        mainmenu_button_mist.place(relx=0.5,rely=0.5, anchor="center")



def end_screen(frm):
    """Function to show the end screen when there are no more flashcards."""

    global qnum,buttons_to_resize, labels_to_resize,score

    for child in frm.winfo_children():
        child.pack_forget()  # Erases everything on the screen if there are no more flashcards

    qnum.pack_forget()
    title=tk.Label(frm, text="Finished!", bg=bg_color, font=("Arial", 20),anchor="center")  # Show end message
    title.pack(pady=20)  # Place the end message in the frame
    labels_to_resize.append(title)

    if score==0:
        scoretxt = tk.Label(frm, text=f"You answered correctly to 0/{number} questions!\nYou can do better! 🫡", bg=bg_color, font=("Arial", 20), anchor="center")  # Show bad score
    elif score<=number/2:
        scoretxt = tk.Label(frm, text=f"You answered correctly to {score}/{number} questions!\nYou're getting there 👌", bg=bg_color, font=("Arial", 20), anchor="center")  # Show pretty good score
    elif number/2<score<number:
        scoretxt = tk.Label(frm, text=f"You answered correctly to {score}/{number} questions!\nYou're almost there now! 😯", bg=bg_color, font=("Arial", 20), anchor="center")  # Show very good score
    elif score==number:
        scoretxt = tk.Label(frm, text=f"You answered correctly to {score}/{number} questions!\nPerfect score! 🎉", bg=bg_color, font=("Arial", 20), anchor="center")  # Show very good score

    scoretxt.pack(pady=10)  # Place the score label in the frame
    labels_to_resize.append(scoretxt)

    again=tk.Button(start_win, text="Start Over", bg="orange",activebackground=bg_color, font=("Arial", 15), command=lambda: [start_win.destroy(), start_window()])  # Create a button to start over
    again.place(relx=0.9,rely=0.9,anchor="se")  # Place the start over button in the frame
    buttons_to_resize.append(again)

    if mistakes:  # If there are mistakes, show the view mistakes button
        view=tk.Button(start_win, text="View Mistakes",bg="orange",activebackground=bg_color,font=("Arial",15), command=lambda: [start_win.destroy(),mistakes_window()])
        view.place(relx=0.5,rely=0.9,anchor="s")
        buttons_to_resize.append(view)
    start_win.event_generate("<Configure>",width=start_win.winfo_width(),height=start_win.winfo_height())  # Trigger the configure event to ensure the window is properly sized


def add_score():
    """Function to add score when the answer is incorrect."""
    global score, incorrbtn
    incorrbtn.config(state="disabled")
    nextt.config(state="normal")
    score += 1  # Increment the score
    play_sound(ch1,crrsound)  # Play the correct sound effect

def substract_score():
    """Function to make a noise for the incorrect answer"""
    play_sound(ch2,incrrsound)
    nextt.config(state="normal")
def mistakes_window():
    global bg_color,mist_win,number,frame,qnum,quest,nextt,misscardnumber,answer_label,miss,mainmenu_button_mist
    root.withdraw()

    miss=[]

    mist_win= tk.Toplevel(root)  # Create a new top-level window
    mist_win.title("Understanding...")

    titlefrm = tk.Frame(mist_win, bg=bg_color)  # Create a frame to hold the title
    titlefrm.pack(fill="x", pady=10)

    qnum = tk.Label(titlefrm, text="",bg=bg_color, font=("Arial", 40, "bold"))
    qnum.pack(pady=10)
    labels_to_resize.append(qnum)

    mist_win.bind("<Configure>",
                   lambda event: resize_widgets(event, buttons=buttons_to_resize,labels=labels_to_resize))  # Bind the resize event to the start window
    mist_win.geometry("1600x900")
    mist_win.configure(bg=bg_color)
    mist_win.resizable(True, True)  # Allow resizing of the window

    misscardnumber=0  # Initialize flashcard number

    for front, (back, missnumber) in mistakes.items():
        miss.append((front, back, missnumber))

    qnum.config(text=f"Mistake #{misscardnumber+1}")  # Update the title with the current flashcard number
    labels_to_resize.append(qnum)  # Adding question number label to the list of labels to resize

    frame = tk.Frame(mist_win, bg=bg_color)
    frame.pack(fill="x", pady=5, padx=10)  # Place the frame in the start window

    qtext2=tk.Label(frame, text="Q:", font=("Arial", 20), bg=bg_color)
    qtext2.pack(side="left", padx=(0,10))
    labels_to_resize.append(qtext2)


    quest=tk.Label(frame, text=front, font=("Arial", 20), bg=bg_color)
    quest.pack(side="left", padx=(0,10))
    labels_to_resize.append(quest)

    anstxt=tk.Label(frame, text="A:", font=("Arial", 20), bg=bg_color)
    anstxt.pack(side="left", padx=(10,0))
    labels_to_resize.append(anstxt)

    answer_label = tk.Label(frame, text=back, font=("Arial", 20), bg=bg_color)
    answer_label.pack(side="left")
    labels_to_resize.append(answer_label)

    nextt=tk.Button(frame, text="Next", bg="orange",activebackground=bg_color , font=("Arial", 15),command=show_next_mistake)  # Create a button to go to the next flashcard
    nextt.pack(side="right", padx=(5,10))  # Place the next button on the right side of the frame
    buttons_to_resize.append(nextt)

    mainmenu_button_mist = tk.Button(mist_win, text="Main Menu",bg="orange"
                                ,activebackground=bg_color, font=("Arial", 50),
                                command=lambda: [mist_win.destroy(), root.deiconify()])
    mainmenu_button_mist.place(relx=0.1,rely=0.9, anchor="sw")
    buttons_to_resize.append(mainmenu_button_mist)


    mist_win.protocol("WM_DELETE_WINDOW", on_close)
    mist_win.update_idletasks()


def start_window():
    """Function to start the main window of the application."""
    global cards,bg_color,flashcards,start_win,number,frm,qnum,quest,ans_label,nextt,show,corrbtn,score,incorrbtn,mistakes,labels_to_resize,buttons_to_resize
    root.withdraw()

    cards=[]
    mistakes.clear()  # Clear the mistakes dictionary to ensure it starts fresh
    start_win= tk.Toplevel(root)
    start_win.title("Learning...")
    start_win.geometry("1600x900")
    start_win.configure(bg=bg_color)

    titlefrm = tk.Frame(start_win, bg=bg_color)  # Create a frame to hold the title
    titlefrm.pack(fill="x", pady=10)

    qnum = tk.Label(titlefrm, text="",bg=bg_color, font=("Arial", 40, "bold"))
    qnum.pack(pady=10)

    start_win.resizable(True, True)  # Allow resizing of the window

    number = 1  # Initialize flashcard number
    score= 0  # Initialize score

    cards=list(flashcards.items())  # Create a list of flashcards from the loaded flashcards
    if not cards:
        messagebox.showerror("Error", "No flashcards available. Please add flashcards in the edit window.")
        start_win.destroy()
        root.deiconify()

    random.shuffle(cards)  # Shuffle the flashcards to randomize the order

    front, back = cards[0]  # Get the front and back of the first flashcard

    qnum.config(text=f"Question #{number}")  # Update the title with the current flashcard number
    labels_to_resize.append(qnum)

    frm = tk.Frame(start_win, bg=bg_color)
    frm.pack(fill="x", pady=5, padx=10)

    q_row = tk.Frame(frm, bg=bg_color)  # Create a frame to hold the question label
    q_row.pack(fill="both", expand=True)

    buttons_row = tk.Frame(frm, bg=bg_color)  # Create a frame to hold the buttons
    buttons_row.pack(side="bottom",fill="x")

    a_row = tk.Frame(frm, bg=bg_color)
    a_row.pack(fill="both", expand=True)

    qtext=tk.Label(q_row, text="Q:", font=("Arial", 20), bg=bg_color)
    qtext.pack(side="left", padx=(0,10))
    labels_to_resize.append(qtext)

    quest=tk.Label(q_row, text=front, font=("Arial", 20), bg=bg_color,justify="left",anchor="w",wraplength=900)
    quest.pack(side="left", padx=(0,10))
    labels_to_resize.append(quest)

    anstxt=tk.Label(a_row, text="A:", font=("Arial", 20), bg=bg_color)
    anstxt.pack(side="left", padx=(10,0))
    labels_to_resize.append(anstxt)

    ans_label = tk.Label(a_row, text="", font=("Arial", 20), bg=bg_color, justify="left",anchor="w",wraplength=900)
    ans_label.pack(side="left",fill="x",expand=True)
    labels_to_resize.append(ans_label)

    corrbtn = tk.Button(buttons_row, text="Correct", bg="green",activebackground=bg_color, font=("Arial", 10))  # Create a button for correct answer
    corrbtn.pack(side="right", padx=10,pady=5)
    buttons_to_resize.append(corrbtn)
    corrbtn.config(command=lambda buton=corrbtn :(add_score(),buton.config(state="disabled")),state="disabled") #Add functionality to the button

    incorrbtn = tk.Button(buttons_row, text="Incorrect", bg="red",activebackground=bg_color, font=("Arial", 10),state="disabled")  # Create a button for incorrect answer
    incorrbtn.pack(side="right", padx=(10),pady=(5))  # Place the correct button on the right side of the frame
    buttons_to_resize.append(incorrbtn)
    incorrbtn.config(command=lambda buton=corrbtn, f=front,b=back,incrr=incorrbtn,n=number  :(substract_score(),buton.config(state="disabled"),mistakes.__setitem__(f,[b,n]),incrr.config(state="disabled"))) #Add functionality to the button


    nextt=tk.Button(buttons_row, text="Next", bg="orange",activebackground=bg_color , font=("Arial", 15), command=lambda:(show_next_normal(),show.config(state="normal")),state="disabled")  # Create a button to go to the next flashcard
    nextt.pack(side="right", padx=(5))
    buttons_to_resize.append(nextt)


    show=tk.Button(buttons_row, text="Show Answer", bg="orange",activebackground=bg_color, font=("Arial", 15), command=lambda a=ans_label,c=anstxt: (
        c.config(text="A:"),a.config(text=back), show.config(state="disabled"),
        corrbtn.config(state="normal"),incorrbtn.config(state="normal")))  # Create a button to show the answer
    show.pack(side="right",padx=10)
    buttons_to_resize.append(show)


    mainmenu_button = tk.Button(start_win, text="Main Menu",bg="orange"
                                ,activebackground=bg_color, font=("Arial", 50),
                                command=lambda: [start_win.destroy(), root.deiconify()])
    mainmenu_button.place(relx=0.1,rely=0.9, anchor="sw")
    buttons_to_resize.append(mainmenu_button)

    start_win.bind("<Configure>",
                   lambda event: resize_widgets(event, buttons=buttons_to_resize,labels=labels_to_resize))  # Bind the resize event to the start window
    start_win.protocol("WM_DELETE_WINDOW", on_close)
    start_win.update_idletasks()

def edit_window():
    """Function to start the edit window of the application."""

    global bg_color, flashcards
    buttons_to_resize = []
    root.withdraw()


    maxcharacters = 40  # Maximum characters allowed for the front and back of the flashcard

    edit_window= tk.Toplevel(root)
    edit_window.title("Editing...")
    edit_window.geometry("1600x900")
    edit_window.configure(bg=bg_color)
    edit_window.resizable(True, True)  # Allow resizing of the window

    edit_window.focus()

    header = tk.Frame(edit_window, bg=bg_color)
    header.pack(fill="x")  #
    middle = tk.Frame(edit_window, bg=bg_color)  #
    middle.pack(expand=True, fill="both")

    canvas = tk.Canvas(middle, bg=bg_color,highlightthickness=0)
    canvas.pack(side="left", expand=True, fill="both")

    scroll= tk.Scrollbar(middle, orient="vertical", command=canvas.yview)  # Create a vertical scrollbar for the canvas
    scroll.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scroll.set)  # Configure the canvas to use the scrollbar

    scroll_frame = tk.Frame(canvas, bg=bg_color)  # Create a frame to hold the scrollable content
    canvas.create_window((0, 0), window=scroll_frame, anchor="nw") # Create a window in the canvas to hold the scrollable content

    def on_frame_configure(event):
        """Function to handle frame configuration."""
        canvas.configure(scrollregion=canvas.bbox("all"))
    scroll_frame.bind("<Configure>", on_frame_configure)  # Bind the frame configuration event to the scroll frame

    canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)),"units"))  # Bind the canvas configuration event to the scroll frame

    if not flashcards:  # If no flashcards are loaded, show a message
        title=tk.Label(header, text="No flashcards available", bg=bg_color, font=("Arial", 20))
        title.pack(pady=20,padx=10)
        labels_to_resize.append(title)

    else:
        title=tk.Label(header, text="Your flashcards:", bg=bg_color, font=("Arial", 20))
        title.pack(pady=20,padx=10)
        labels_to_resize.append(title)
        for front, back in flashcards.items():
            frm = tk.Frame(scroll_frame, bg=bg_color)
            frm.pack(fill="x", pady=5, padx=10)


            q=tk.Label(frm, text="Q:",font=("Arial",20), bg=bg_color)
            q.pack(side="left", padx=(0,10))
            labels_to_resize.append(q)

            que=tk.Label(frm, text=front,font=("Arial",20), bg=bg_color)
            que.pack(side="left", padx=(0,10))
            labels_to_resize.append(que)

            a=tk.Label(frm, text="A:",font=("Arial",20), bg=bg_color)
            a.pack(side="left", padx=(10,0))
            labels_to_resize.append(a)

            ans=tk.Label(frm, text=back, font=("Arial", 20), bg=bg_color)
            ans.pack(side="left")  # Create a label for the back of the flashcard
            labels_to_resize.append(ans)

            delete=tk.Button(frm, text="Delete", bg="red", font=("Arial", 15), command=lambda f=front, row=frm: (flashcards.pop(f,None), save_flashcards(), row.destroy()))  # Create a button to delete the flashcard
            delete.pack(side="right", padx=(5))
            buttons_to_resize.append(delete)

            def make_save_handler(entry_widget):
                def _save_back(*_):
                    global flashcards
                    flashcards[front] = entry_widget.get()
                    save_flashcards() # Save the flashcards to the JSON file
                return _save_back


    def add_card():
        """Function to add a new flashcard."""
        global flashcards, bg_color


        add = tk.Toplevel(edit_window)
        add.title("Add Card")
        add.geometry("500x300")
        add.configure(bg=bg_color)
        add.resizable(False, False)  # Disable resizing of the add card window

        tk.Label(add, text="Front:",font=("Arial",16), bg=bg_color).pack(pady=(20, 0))  # Create a label for the front of the flashcard
        front_entry = tk.Entry(add,width=40, font=("Arial", 16))
        front_entry.pack(fill="x", padx=20, pady=(0, 40), ipady=4)

        tk.Label(add, text="Back:",font=("Arial",16), bg=bg_color).pack()
        back_entry = tk.Entry(add,width=40, font=("Arial", 16))
        back_entry.pack(fill="x", padx=20,pady=(0,20), ipady=4)

        def on_add():
            f = front_entry.get().strip()
            b = back_entry.get().strip()
            if len(f)==0 or len(b)==0:
                messagebox.showerror("Error", "Both front and back must be filled out!")
            elif len(f) > maxcharacters or len(b) > maxcharacters:
                if len(f) > maxcharacters and len(b) > maxcharacters:
                    messagebox.showerror("Error", f"Front and back must be less than {maxcharacters} characters,\nwhile both are {len(f)} and {len(b)} characters long respectively.")
                    return
                if len(f) > maxcharacters:
                    messagebox.showerror("Error", f"Front and back must be less than {maxcharacters} characters,\nwhile the front of the card is {len(f)} characters long.")
                    front_entry.focus()
                    return
                elif len(b) > maxcharacters:
                    messagebox.showerror("Error", f"Front and back must be less than {maxcharacters} characters,\nwhile the back of the card is {len(b)} characters long.")
                    back_entry.focus()
                    return
                return
            elif f in flashcards and flashcards[f] == b:
                messagebox.showerror("Error", "This flashcard already exists!")
            else:
                flashcards[f] = b
                add.destroy() #exit the add card window
                frm = tk.Frame(scroll_frame, bg=bg_color)
                frm.pack(fill="x", pady=5, padx=10)
                tk.Label(frm, text="Q:", font=("Arial", 20), bg=bg_color).pack(side="left", padx=(0,10))
                tk.Label(frm, text=f, bg=bg_color,font=("Arial",20)).pack(side="left", padx=(0,10))
                tk.Label(frm, text="A:", font=("Arial", 20), bg=bg_color).pack(side="left", padx=(10,0))
                tk.Label(frm,text=b,bg=bg_color,font=("Arial",20)).pack(side="left")
        tk.Button(add, text="Add",font=("Arial",20),bg="orange", command=on_add).pack(pady=10)

    addflsh=tk.Button(header, text="Add Flashcard",bg="orange",font=("Arial",17), command=add_card)
    addflsh.pack(side="right", padx=10, pady=10)  # Place the add flashcard button on the right side of the header
    buttons_to_resize.append(addflsh)

    footer=tk.Frame(edit_window, bg=bg_color)  # Create a frame to hold the footer
    footer.pack(fill="x", pady=10)

    save_lbl=tk.Label(footer, text="Changes are \nsaved automatically! 😊",bg=bg_color, font=("Arial Narrow", 20))
    save_lbl.pack(side="right", padx=10, pady=10)
    labels_to_resize.append(save_lbl)

    mainmenu_button = tk.Button(footer, text="Main Menu",bg="orange",
                                activebackground=bg_color, font=("Arial", 20),
                                command=lambda: [edit_window.destroy(), root.deiconify()])
    mainmenu_button.pack(side="left", padx=10, pady=10)  # Place the main menu button in the footer
    buttons_to_resize.append(mainmenu_button)
    edit_window.bind("<Configure>",
                lambda event: resize_widgets(event, buttons=buttons_to_resize,labels=labels_to_resize))  # Bind the resize event to the edit window
    edit_window.protocol("WM_DELETE_WINDOW", on_close)  # Handle window close event
    edit_window.update_idletasks()

def resize_widgets(event, buttons=None, labels=None):
    """Resize multiple buttons and labels at once."""
    if event.widget == event.widget.winfo_toplevel(): # Check if the event is triggered by the top-level window
        min_font = 12  # Minimum font size
        max_font = 32  # Maximum font size
        new_font_size = int(min(max_font,max(min_font, (event.width ** 0.6)//3))) # Calculate new font size based on window width
        font = tkFont.Font(family="Arial", size=new_font_size)
        if buttons:
            for btn in buttons:
                try:
                    btn.config(font=font)
                except Exception:
                    pass
        if labels:
            for lbl in labels:
                try:
                    lbl.config(font=("Arial", new_font_size))
                except Exception:
                    pass

if __name__=="__main__":
    main()
