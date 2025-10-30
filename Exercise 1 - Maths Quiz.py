import tkinter as tk
from tkinter import ttk
import random, os, sys, threading, time
import winsound
import pygame
import threading

# initialize the pygame mixer to handle sound
pygame.mixer.init()

# load the 'correct', 'victory', and 'lose' sound files
correct_sound = pygame.mixer.Sound("correct.mp3")  
victory_sound = pygame.mixer.Sound("victory.mp3")  
lose_sound = pygame.mixer.Sound("lose.mp3")  

# ---------------- SOUND EFFECTS ----------------
def play_correct():
    correct_sound.play()  # play the 'correct' audio when the user answers correctly

def play_wrong():
    threading.Thread(target=lambda: winsound.Beep(200, 350)).start()  # play a soft beep for wrong answers

def play_victory():
    victory_sound.play()  # play the victory sound when the user wins the game

def play_lose():
    lose_sound.play()  # play the losing sound when the user scores less than 60

# ---------------- QUIZ LOGIC ----------------
def displayMenu():
    clear_frame()  # clear previous content in the window
    root.configure(bg="#f2f3f7")  # set background color
    tk.Label(root, text="DIFFICULTY LEVEL", font=("Helvetica Neue", 22, "bold"), bg="#f2f3f7", fg="#333").pack(pady=20)  # display the difficulty level header
    
    # create buttons for each difficulty level
    for text, lvl in [("1. Easy (1-digit)", "easy"), ("2. Moderate (2-digit)", "moderate"), ("3. Advanced (4-digit)", "advanced")]:
        btn = tk.Button(root, text=text, font=("Segoe UI", 12), bg="#4C8BF5", fg="white", width=20, height=1, relief="flat", bd=0, cursor="hand2", command=lambda l=lvl: start_quiz(l))
        # apply hover effect to each button
        btn.bind("<Enter>", lambda e, btn=btn: btn.configure(bg="#0066cc"))
        btn.bind("<Leave>", lambda e, btn=btn: btn.configure(bg="#4C8BF5"))
        btn.pack(pady=5)  # add button to the window
    
    # buttons for "View Leaderboard" and "Quit"
    tk.Button(root, text="🏆 View Leaderboard", font=("Segoe UI", 12), bg="#4C8BF5", fg="white", width=20, height=1, relief="flat", bd=0, cursor="hand2", command=display_leaderboard).pack(pady=5)
    
    # "Quit" button to exit the app
    tk.Button(root, text="Quit", font=("Segoe UI", 12), bg="#4C8BF5", fg="white", width=20, height=1, relief="flat", bd=0, cursor="hand2", command=root.quit).pack(pady=20)

def randomInt(level):
    # return a random integer based on the difficulty level
    return random.randint(1, 9) if level=="easy" else random.randint(10, 99) if level=="moderate" else random.randint(1000, 9999)

def decideOperation(): 
    # randomly decide whether to add or subtract in the problem
    return random.choice(["+", "-"])

def displayProblem():
    clear_frame()  # clear the previous content
    global attempt, ans_entry
    attempt = 1  # initialize attempt count for each question
    num1, num2, op = randomInt(difficulty), randomInt(difficulty), decideOperation()  # generate random numbers and operation
    problems.append((num1, op, num2))  # store the current problem in the problems list

    # display question number and the current problem
    tk.Label(root, text=f"Question {len(problems)}/10", font=("Segoe UI", 13), bg="#f2f3f7", fg="#333").pack(pady=10)
    question.set(f"{num1} {op} {num2} = ?")  # set the question text
    q_label = tk.Label(root, textvariable=question, font=("Segoe UI Semibold", 28), bg="#f2f3f7", fg="#333")
    q_label.pack(pady=10)

    # input field for the user to enter their answer
    ans_entry = tk.Entry(root, font=("Segoe UI", 16), justify='center', relief="solid", bd=1)
    ans_entry.pack(pady=8)
    ans_entry.focus()  # focus on the input field
    root.bind('<Return>', lambda e: check_answer(num1, num2, op, ans_entry))  # allow submission using the "Enter" key

    # submit button for the answer
    tk.Button(root, text="Submit Answer", font=("Segoe UI", 12), bg="#4C8BF5", fg="white", width=20, height=1, relief="flat", bd=0, cursor="hand2", command=lambda: check_answer(num1, num2, op, ans_entry)).pack(pady=10)
    
    # clear previous feedback message
    feedback.set("")  # reset feedback message
    tk.Label(root, textvariable=feedback, font=("Segoe UI", 13), bg="#f2f3f7", fg="#333").pack(pady=5)

    val = (len(problems) - 1) * 10  # calculate the progress percentage
    update_progress_color(val)  # update progress bar color based on percentage
    pb = ttk.Progressbar(root, orient='horizontal', length=300, mode='determinate', style="Custom.Horizontal.TProgressbar")
    pb['value'] = val
    pb.pack(fill='x', padx=20, pady=15)
    progress_label.set(f"Progress: {len(problems)-1}/10 ({val}%)")  # update progress label
    tk.Label(root, textvariable=progress_label, font=("Segoe UI", 10), bg="#f2f3f7", fg="#444").pack()

def flash_bg(color):
    root.configure(bg=color)  # change background color temporarily
    root.update()
    time.sleep(0.1)  # pause for effect
    root.configure(bg="#f2f3f7")  # reset background color

def update_progress_color(v):
    # change progress bar color based on the score percentage
    if v < 40: style.configure("Custom.Horizontal.TProgressbar", background="#ff4d4d")
    elif v < 80: style.configure("Custom.Horizontal.TProgressbar", background="#ffcc00")
    else: style.configure("Custom.Horizontal.TProgressbar", background="#00b300")

def isCorrect(user_ans, correct_ans): 
    # check if the user's answer is correct
    return user_ans == correct_ans

def check_answer(a, b, op, entry_widget):
    global score, attempt
    try:
        ans = int(entry_widget.get())  # try to convert the user's input to an integer
    except ValueError:
        feedback.set("⚠️ Please enter a number.")  # show an error if input is not a number
        play_wrong(); flash_bg("#FFD6D6")  # play wrong sound and flash background color
        return

    correct = a + b if op == "+" else a - b  # calculate the correct answer
    if isCorrect(ans, correct):
        play_correct(); flash_bg("#D9FDD3")  # play correct sound and flash background color
        if attempt == 1: score += 10; feedback.set("✅ Correct! +10 🎉")  # award 10 points for correct answer on first attempt
        else: score += 5; feedback.set("✅ Correct (2nd try)! +5 😄")  # award 5 points for second attempt
        root.unbind('<Return>')  # unbind the "Enter" key
        root.after(1000, next_question)  # show next question after 1 second
    else:
        play_wrong(); flash_bg("#FFD6D6")  # play wrong sound and flash background color
        if attempt == 1:
            attempt += 1  # increment the attempt count
            feedback.set("❌ Incorrect! Try again 😅")  # prompt the user to try again
            entry_widget.delete(0, tk.END)  # clear the input field
        else:
            feedback.set(f"❌ Wrong again! The answer was {correct} 😔")  # show the correct answer after two attempts
            root.unbind('<Return>')  # unbind the "Enter" key
            root.after(1200, next_question)  # show the next question after 1.2 seconds

def next_question():
    if len(problems) < 10: displayProblem()  # display next question if there are still remaining questions
    else: displayResults()  # if 10 questions are completed, show results

# ---------------- RESULTS & LEADERBOARD ----------------
def displayResults():
    clear_frame()  # clear the window to display results
    tk.Label(root, text="Quiz Completed! 🎯", font=("Segoe UI Semibold", 22), bg="#f2f3f7", fg="#2a2a2a").pack(pady=20)
    tk.Label(root, text=f"Final Score: {score}/100", font=("Segoe UI", 16), bg="#f2f3f7").pack(pady=10)
    grade = "A+" if score>=90 else "A" if score>=80 else "B" if score>=70 else "C" if score>=60 else "F"  # calculate grade based on score
    tk.Label(root, text=f"Rank: {grade}", font=("Segoe UI", 16), bg="#f2f3f7").pack(pady=10)
    
    # play the victory sound for A+ and A, or the lose sound for F
    if grade=="A+":
        play_victory()
    else:
        play_lose()

    tk.Label(root, text="Enter your name:", font=("Segoe UI", 12), bg="#f2f3f7").pack(pady=5)
    name_entry = tk.Entry(root, font=("Segoe UI", 14))
    name_entry.pack(pady=5); name_entry.focus()

    def save_and_show():
        name = name_entry.get().strip() or "Anonymous"  # get name or set as "Anonymous"
        save_score(name, score, difficulty)
        display_leaderboard()

    # buttons for saving the score, playing again, or quitting
    tk.Button(root, text="💾 Save & View Leaderboard", **btn_style, command=save_and_show).pack(pady=10)
    tk.Button(root, text="Play Again", **btn_style, command=displayMenu).pack(pady=5)
    tk.Button(root, text="Quit", **btn_style, command=root.quit).pack(pady=5)

def save_score(name, score, level):
    filename = f"leaderboard_{level}.txt"  # file to store leaderboard based on difficulty level
    scores=[]
    if os.path.exists(filename):
        with open(filename) as f:
            for line in f:
                if "," in line:
                    n,s=line.strip().split(","); scores.append((n,int(s)))  # read the scores
    scores.append((name,score))  # add the current score to the leaderboard
    scores.sort(key=lambda x:x[1],reverse=True)  # sort scores in descending order
    scores=scores[:5]  # keep top 5 scores
    with open(filename,"w") as f:
        for n,s in scores: f.write(f"{n},{s}\n")  # write the leaderboard to file

def display_leaderboard():
    clear_frame()  # clear the window to show leaderboard
    tk.Label(root, text="🏆 TOP 5 SCORES 🏆", font=("Segoe UI Semibold", 20), bg="#f2f3f7", fg="#1a1a1a").pack(pady=20)
    filename = f"leaderboard_{difficulty}.txt"
    if not os.path.exists(filename):  # if no leaderboard file exists, show a message
        tk.Label(root, text="No scores yet! Play to add yours 🎮", font=("Segoe UI", 12), bg="#f2f3f7").pack(pady=10)
    else:
        with open(filename) as f:
            for i, line in enumerate(f,1):
                if "," in line:
                    name,s=line.strip().split(",")
                    tk.Label(root, text=f"{i}. {name} — {s} pts", font=("Segoe UI",14), bg="#f2f3f7").pack()
    tk.Button(root, text="⬅ Back to Menu", **btn_style, command=displayMenu).pack(pady=20)

# ---------------- STARTUP ----------------
def start_quiz(level):
    global difficulty, score, problems
    difficulty, score, problems = level, 0, []
    feedback.set("")  # Clear feedback at the start of a new game
    progress_label.set("Progress: 0/10 (0%)")
    displayProblem()

def clear_frame():
    for w in root.winfo_children(): w.destroy()  # remove all widgets from the window

# ---------------- MAIN APP ----------------
root=tk.Tk()
root.title("Arithmetic Quiz 🎓")
root.geometry("480x460")
root.configure(bg="#f2f3f7")

# Button styling
btn_style = {
    "font": ("Segoe UI Semibold", 12),
    "bg": "#4C8BF5",
    "fg": "white",
    "activebackground": "#0066cc",
    "activeforeground": "white",
    "relief": "flat",
    "bd": 0,
    "width": 20,
    "height": 1,
    "cursor": "hand2"
}

style=ttk.Style()
style.theme_use('clam')
style.configure("Custom.Horizontal.TProgressbar", thickness=18, background="#4C8BF5")

question,feedback,progress_label=tk.StringVar(),tk.StringVar(),tk.StringVar()
problems,score=[],0

displayMenu()  # start the quiz with the difficulty menu
root.mainloop()  # run the Tkinter main event loop
