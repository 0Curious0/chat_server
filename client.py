# importing modules
import socket
import time
import threading
import tkinter as tk
from tkinter import scrolledtext
from tkinter import simpledialog

HOST = '0.0.0.0'
PORT = 5050
ADDRESS = (HOST, PORT)
HEADER = 64
NAME_HEADER = 10
DISCONNECT = "!DISCONNECT"
FORMAT = 'utf-8'
connection = True

messages = []


def name_send():
    name = simpledialog.askstring("Name", "Enter your name:")

    if name:
        name = name.encode(FORMAT)
        len_name = str(len(name)).encode(FORMAT)
        
        # check if the name is not too much long
        if len(len_name) > NAME_HEADER:
            tk.messagebox.showerror("Error", "Name too long.")
            name_send()

        # makes the len on len(name) 10 bytes by adding empty string
        len_name += b' ' * (NAME_HEADER - len(len_name))

        client.send(len_name)
        client.send(name)

    else:
        name_send()


def msg_take():
    global connection

    while connection:
        # receive the length of the upcoming message first
        msg_length = client.recv(HEADER + NAME_HEADER + 1).decode()

        if msg_length:
            msg_length = int(msg_length)
            msg = client.recv(msg_length).decode()

            messages.append(msg)
            show_message(msg)


def msg_send():
    global connection

    msg = msg_entry.get()
    msg_entry.delete(0, tk.END)

    if msg:
        msg_decode = msg
        msg = msg.encode(FORMAT)
        msg_len = str(len(msg)).encode(FORMAT)

        if len(msg_len) > HEADER:  # checks if the msg is not too much long
            tk.messagebox.showerror("Error", "Message too long.")
            return
            
        # makes the len of  msg len = 64 bytes by adding b' '
        msg_len += b' ' * (HEADER - len(msg_len))
        client.send(msg_len)
        client.send(msg)

        if msg_decode == "!DISCONNECT":
            # checks if the user has sent the disconnection message
            connection = False

            show_message("[Successfully disconnected from the server]")
            print("\n[Successfully disconnected from the server]")



def show_message(msg):
    chat_display.configure(state='normal')
    chat_display.insert(tk.END, msg + '\n')
    chat_display.configure(state='disabled')
    chat_display.see(tk.END)


if __name__ == '__main__':
    while True:

        ask_for_connection = input("Do you want to connect to our server [y/n] : ").strip()

        if ask_for_connection.lower() == "y":

            # Tkinter GUI setup
            root = tk.Tk()
            root.title("Chat Client")
            root.resizable(True, True)

            chat_display = scrolledtext.ScrolledText(root, wrap=tk.WORD, state='disabled', width=80, height=25)
            msg_entry = tk.Entry(root, width=70)
            send_button = tk.Button(root, text="Send", width=10)


            root.grid_rowconfigure(0, weight=1)
            root.grid_columnconfigure(0, weight=1)

            chat_display.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
            msg_entry.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
            send_button.grid(row=1, column=1, padx=10, pady=10)

            send_button.config(command=msg_send)
            msg_entry.bind("<Return>", lambda event: msg_send())

            # Connecting
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect(ADDRESS)
            
            print("[CONNECTED] Connected to CHAT SERVER : Send !DISCONNECT to disconnect")
            print("[INFO] Press enter after writing to send the message ")
            print("[NOTE] If you don't want to send msg but want to see others then only hit enter")
            print("[NOTE] If no message is showing that means that no message has been sent by others")
            print("[NOTE] Disconnect properly by sending !DISCONNECT msg otherwise you will face some error")

            time.sleep(2)

            name_send()

            t_recv = threading.Thread(target=msg_take)
            t_recv.start()

            root.mainloop()

            root.quit()


            break


        elif ask_for_connection.lower() == "n":
            print("Ok but I will suggest you to try our server")
            break

        else:
            print("Please enter y or n")
            continue
