# auction_tk.py
# Requires: pillow (pip install pillow)
import json, os, time, tkinter as tk
from tkinter import messagebox, simpledialog
from PIL import Image, ImageTk

STATE_FILE = "auction_state.json"
PLAYER_NUM = 87    # current page/player
PLAYER_NAME = "Junayed Ahmed"
PLAYER_IMAGE = "Junayed Ahmed.png"   # change if needed

TEAM_NAMES = {
    'A': "Team Azhar", 'B': "Team Shihab", 'C': "Team Rayeed", 'D': "Team Fahim",
    'E': "Team Nabil", 'F': "Team Sadab", 'G': "Team Isnain", 'H': "Team Meheraj",
    'I': "Team Adnan", 'J': "Team Sami"
}
TEAM_KEYS = {'1':'A','2':'B','3':'C','4':'D','5':'E','6':'F','7':'G','8':'H','9':'I','0':'J'}

def make_default_state():
    teams = {k:1040 for k in TEAM_NAMES.keys()}
    players = {i: {"status": "available", "team": None, "price": 0} for i in range(1, 201)}
    return {
        "teams": teams,
        "players": players,
        "soldOrder": [],
        "unsoldOrder": [],
        "flashTeam": None
    }

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE,"r") as f:
                return json.load(f)
        except Exception:
            return make_default_state()
    return make_default_state()

def save_state(s):
    with open(STATE_FILE,"w") as f:
        json.dump(s, f)

state = load_state()

# ---------- TK UI ----------
root = tk.Tk()
root.title(f"Player {PLAYER_NUM} - Football Fest")
root.geometry("1350x720")
root.configure(bg="#e9e7f4")

# Left: player info
left = tk.Frame(root, bg="#e9e7f4")
left.place(x=60, y=40)

lbl_event = tk.Label(left, text="NASCC FOOTBALL FEST 2025", font=("Segoe UI", 16, "bold"), bg="#e9e7f4", fg="#2a64d8")
lbl_event.pack(anchor="w")

lbl_pid = tk.Label(left, text=f"Player {PLAYER_NUM}", font=("Segoe UI", 18, "bold"), bg="#e9e7f4", fg="#1c8a2c")
lbl_pid.pack(anchor="w", pady=(18,4))

lbl_name = tk.Label(left, text=PLAYER_NAME, font=("Segoe UI", 36, "bold"), bg="#e9e7f4")
lbl_name.pack(anchor="w")

lbl_info = tk.Label(left, text="SSC-21     Available: 11, 13, 14, 15, 16", font=("Segoe UI", 14), bg="#e9e7f4")
lbl_info.pack(anchor="w", pady=8)

lbl_role = tk.Label(left, text="Goalkeeper", font=("Segoe UI", 20, "bold"), bg="#e9e7f4")
lbl_role.pack(anchor="w", pady=8)

# Sold display (will update)
sold_label = tk.Label(left, text="", bg="#0e8f1d", fg="white", font=("Segoe UI", 20, "bold"), padx=40, pady=12)
sold_label.pack(anchor="w", pady=20, fill='x')

# Center: price button
center_frame = tk.Frame(root, bg="#e9e7f4")
center_frame.place(x=70, y=320)

price_btn = tk.Button(center_frame, text="Base Price: 20", bg="#8A2BE2", fg="white",
                      font=("Segoe UI", 20, "bold"), padx=20, pady=12)
price_btn.pack()

# Hidden cancel (acts as unsold in HTML)
cancel_btn = tk.Button(center_frame, text="✖", command=lambda: do_unsold(), state='normal')
cancel_btn.pack_forget()  # keep hidden visually (same behavior as HTML where it's hidden)

# Right: image and vertical buttons
# Player image
img_x = 570
try:
    img = Image.open(PLAYER_IMAGE)
    img = img.resize((380, 560))
    photo = ImageTk.PhotoImage(img)
    img_label = tk.Label(root, image=photo, bg="#e9e7f4")
    img_label.place(x=img_x, y=40)
except Exception:
    img_label = tk.Label(root, text="[Player Image Missing]", font=("Segoe UI",16), bg="#e9e7f4")
    img_label.place(x=img_x, y=40)

# Right vertical UI buttons
def stub(): pass
btn_frame = tk.Frame(root, bg="#e9e7f4")
btn_frame.place(x=960, y=140)
tk.Button(btn_frame, text="Players", bg="#1e73ff", fg="white", width=12, height=2, command=lambda:toggle_players()).pack(pady=8)
tk.Button(btn_frame, text="Cash", bg="#1db954", fg="white", width=12, height=2, command=lambda:toggle_cash()).pack(pady=8)
tk.Button(btn_frame, text="Unsold", bg="#d11a1a", fg="white", width=12, height=2, command=lambda:toggle_unsold()).pack(pady=8)
tk.Button(btn_frame, text="Reset", bg="#7a7a7a", fg="white", width=12, height=2, command=lambda:reset_auction()).pack(pady=8)

# ---------- Side windows (Players / Cash / Unsold) ----------
players_win = None
cash_win = None
unsold_win = None

def toggle_players():
    global players_win
    if players_win and players_win.winfo_exists():
        players_win.destroy(); players_win = None
    else:
        players_win = tk.Toplevel(root)
        players_win.title("Players")
        players_win.geometry("260x600+1000+60")
        players_win.transient(root)
        lb = tk.Listbox(players_win, font=("Segoe UI",12))
        for i in range(1, 111):
            name = f"Player {i}"
            lb.insert(tk.END, name)
        lb.pack(fill='both', expand=True)
        lb.bind("<Double-Button-1>", lambda e: open_player(lb.get(lb.curselection())))

def toggle_cash():
    global cash_win
    if cash_win and cash_win.winfo_exists():
        cash_win.destroy(); cash_win = None
    else:
        cash_win = tk.Toplevel(root)
        cash_win.title("Purse Remaining")
        cash_win.geometry("260x360+1000+120")
        cash_win.transient(root)
        for k,v in state['teams'].items():
            frame = tk.Frame(cash_win)
            frame.pack(fill='x', padx=8, pady=4)
            tk.Label(frame, text=TEAM_NAMES[k], width=16, anchor='w', font=("Segoe UI",12)).pack(side='left')
            lbl = tk.Label(frame, text=str(v), font=("Segoe UI",14,"bold"))
            lbl.pack(side='right')

def toggle_unsold():
    global unsold_win
    if unsold_win and unsold_win.winfo_exists():
        unsold_win.destroy(); unsold_win = None
    else:
        unsold_win = tk.Toplevel(root)
        unsold_win.title("Unsold Players")
        unsold_win.geometry("260x560+1000+90")
        unsold_win.transient(root)
        ul = tk.Listbox(unsold_win, font=("Segoe UI",12))
        for n in state.get('unsoldOrder', []):
            ul.insert(tk.END, f"Player {n}")
        ul.pack(fill='both', expand=True)

def open_player(name):
    messagebox.showinfo("Open Player", f"Would open '{name}' page (not implemented)")

# ---------- Auction logic (ported from your Player 87 HTML) ----------
current_player = PLAYER_NUM

def can_afford(team, amount):
    return state['teams'][team] >= amount

def update_team_cash(team, amount):
    state['teams'][team] = max(0, state['teams'][team] - amount)
    state['flashTeam'] = team
    save_state(state)
    # flash effect: briefly change sold_label border
    root.after(1, refresh_cash_flash)

def ensure_removed_from_unsold_order(n):
    if n in state['unsoldOrder']:
        state['unsoldOrder'].remove(n)

def ensure_removed_from_sold_order(n):
    if n in state['soldOrder']:
        state['soldOrder'].remove(n)

def complete_sale(team, price):
    global state
    if not current_player:
        return False
    p = current_player
    if not can_afford(team, price):
        messagebox.showwarning("Insufficient", f"{TEAM_NAMES[team]} doesn't have enough balance ({state['teams'][team]}). Cannot buy at {price}.")
        return False
    state['players'][str(p)] = {"status":"sold","team":team,"price":price,"ts":int(time.time())}
    ensure_removed_from_sold_order(p)
    state['soldOrder'].insert(0,p)
    ensure_removed_from_unsold_order(p)
    update_team_cash(team, price)
    save_state(state)
    refresh_all()
    return True

def mark_unsold(player_num):
    p = player_num
    state['players'][str(p)] = {"status":"unsold","team":None,"price":0,"ts":int(time.time())}
    ensure_removed_from_sold_order(p)
    if p in state['unsoldOrder']:
        state['unsoldOrder'].remove(p)
    state['unsoldOrder'].insert(0, p)
    save_state(state)
    refresh_all()

# Price button state variables (per-page)
current_price = 20
started = False
ended = False

def sync_current_player_state_ui():
    global current_price, started, ended
    obj = state['players'].get(str(current_player), None)
    if not obj or obj.get('status') == 'available':
        price_btn.config(text=(f"Bidding Price: {current_price}" if started else "Base Price: 20"), bg="#8A2BE2", fg="white")
        ended = False
    elif obj.get('status') == 'sold':
        price_btn.config(text=f"Sold to {TEAM_NAMES[obj['team']]} at {obj['price']}", bg="green", fg="white")
        ended = True
    elif obj.get('status') == 'unsold':
        price_btn.config(text="UNSOLD", bg="red", fg="white")
        ended = True
    # update sold label
    if obj and obj.get('status') == 'sold':
        sold_label.config(text=f"Sold to {TEAM_NAMES[obj['team']]} at {obj['price']}", bg="#0e8f1d")
    elif obj and obj.get('status') == 'unsold':
        sold_label.config(text="UNSOLD", bg="#d11a1a")
    else:
        sold_label.config(text="")

def do_bidding(event=None):
    global started, current_price, ended
    if ended: return
    if not started:
        started = True
        current_price = 20
    else:
        current_price += 10
    price_btn.config(text=f"Bidding Price: {current_price}", bg="green", fg="white")

def team_wins(team):
    global ended
    if ended: return
    final_price = current_price if started else current_price
    ok = complete_sale(team, final_price)
    if ok:
        ended = True
        price_btn.config(text=f"Sold to {TEAM_NAMES[team]} at {final_price}", bg="green", fg="white")

def do_unsold(event=None):
    global started, current_price, ended
    # if already UNSOLD → restart
    if ended and price_btn['text'] == 'UNSOLD':
        ended = False; started = False; current_price = 20
        price_btn.config(text='Base Price: 20', bg="#8A2BE2", fg="white")
        state['players'][str(current_player)]['status'] = 'available'
        save_state(state)
        refresh_all()
        return
    # mark unsold
    mark_unsold(current_player)
    ended = True
    price_btn.config(text='UNSOLD', bg="red", fg="white")

# Bind price button click
price_btn.config(command=lambda: price_click())

def price_click():
    # If UNSOLD → restart
    if ended and price_btn['text'] == 'UNSOLD':
        do_unsold()
        return
    do_bidding()

# Keyboard shortcuts binding
def on_key(e):
    key = e.keysym
    # Right arrow: bidding
    if key == "Right":
        # If UNSOLD, restart
        if ended and price_btn['text'] == 'UNSOLD':
            do_unsold(); return
        do_bidding()
    elif key == "Left":
        do_unsold()
    else:
        ch = e.char
        if ch in TEAM_KEYS:
            team_wins(TEAM_KEYS[ch])

root.bind("<Key>", on_key)

# Reset
def reset_auction():
    if not messagebox.askyesno("Reset", "Reset auction to defaults? This will clear all sales and purses."):
        return
    global state
    state = make_default_state()
    save_state(state)
    messagebox.showinfo("Reset", "Auction reset. App will refresh.")
    refresh_all()

# helpers for UI refresh
def refresh_player_sidebar():
    pass

def refresh_cash_flash():
    # just a visual flash (not full sidebar re-render)
    pass

def refresh_all():
    sync_current_player_state_ui()
    # update players/cash/unsold windows if open
    if cash_win and cash_win.winfo_exists():
        toggle_cash()  # destroy
        toggle_cash()  # open fresh
    if unsold_win and unsold_win.winfo_exists():
        toggle_unsold()
        toggle_unsold()
    if players_win and players_win.winfo_exists():
        toggle_players()
        toggle_players()

# initial sync on load
sync_current_player_state_ui()

# expose save / state for debugging (like your HTML exposed auctionState)
def expose_helpers():
    root.auction_state = state
    root.save_auction_state = lambda: save_state(state)

expose_helpers()

root.mainloop()
