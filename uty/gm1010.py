import copy, os, random
from functools import partial
from datetime import datetime
from TartanClasses import MyButtonBox, MyEntry, MyFrame, MyLabel
from TartanClasses import tk, tkfont, ttk
from tartanFunctions import askChoice, askQuestion, placeWindow
from tartanFunctions import showInfo, showWarning

class SudokuApp:
    def __init__(self, parent):
        def sync_position(event=None):
            self.root.place(relx=0.5, rely=0.5, anchor="center")
        self.parent = parent
        self.master = self.parent.winfo_toplevel()
        self.idir = os.getcwd()
        self.root = MyFrame(self.parent)
        self.root.bind("<Escape>", self.doExit)
        self.doSetStyles()
        self.vcmd = (self.parent.register(self.doValidateWidget), "%P")
        self.cells: list[list[MyEntry]] = []
        self.given_mask: list[list[bool]] = [[False] * 9 for _ in range(9)]
        self.doBuildUI()
        self.master.bind("<Configure>", sync_position)
        self.master.after(10, sync_position)
        self.root.wait_window()
        self.master.unbind("<Configure>")

    def doSetStyles(self):
        self.style = ttk.Style(self.root)
        self.style.configure("Board.TFrame", background="#1e293b")
        self.style.configure("Box.TFrame", background="#94a3b8")
        self.default_font = tkfont.nametofont("TkDefaultFont")
        self.font_info = self.default_font.actual()
        self.bold_font = self.default_font
        self.bold_font.configure(weight="bold")
        # User-editable cells
        self.style.configure(
            "Play.TEntry",
            font=self.default_font,
            foreground="#1d4ed8",
            fieldbackground="#ffffff",
            borderwidth=1,
            padding=(4, 6))
        # Locked initial clue cells
        self.style.configure(
            "Given.TEntry",
            font=self.bold_font,
            foreground="#0f172a",
            fieldbackground="#e2e8f0",
            borderwidth=1,
            padding=(4, 6))
        self.style.map(
            "Given.TEntry",
            fieldbackground=[("readonly", "#e2e8f0")],
            foreground=[("readonly", "#0f172a")])
        self.style.configure(
            "Error.TEntry",
            font=self.bold_font,
            foreground="#b91c1c",
            fieldbackground="#fee2e2",
            borderwidth=1,
            padding=(4, 6))
        self.style.configure("Action.MyButton.TButton",
            font=(self.font_info["family"], self.font_info["size"], "bold"),
            padding=(12, 6))
        self.style.configure("New.TLabel", font=(self.font_info["family"],
            self.font_info["size"]))
        self.style.configure("New.TRadiobutton", width=6,
            font=(self.font_info["family"], self.font_info["size"]))

    @staticmethod
    def doValidateWidget(proposed: str) -> bool:
        return proposed == "" or (
            len(proposed) == 1 and proposed in "123456789")

    def doBuildUI(self):
        outer = MyFrame(self.root, padding=4)
        outer.pack()
        board = MyFrame(outer, style="Board.TFrame", padding=3)
        board.pack()
        boxes = [
            [MyFrame(board, style="Box.TFrame", padding=1) for _ in range(3)]
            for _ in range(3)]
        for br in range(3):
            for bc in range(3):
                boxes[br][bc].grid(row=br, column=bc, padx=2, pady=2)
        self.cells = [[None] * 9 for _ in range(9)]
        for r in range(9):
            for c in range(9):
                entry = MyEntry(
                    boxes[r // 3][c // 3],
                    width=2,
                    justify="center",
                    style="Play.TEntry",
                    font=self.style.lookup("Play.TEntry", "font"),
                    validate="key",
                    validatecommand=self.vcmd)
                entry.bind("<Tab>", lambda event: "break")
                for ch in "0123456789":
                    entry.bind("<KeyRelease-%s>" % ch,
                        partial(self.doEntry, entry))
                entry.grid(row=r % 3, column=c % 3, padx=1, pady=1)
                self.cells[r][c] = entry
        self.butts = []
        btn_bar = MyButtonBox(self.root)
        self.butts.append(btn_bar.addButton("Generate", cmd=self.doGenerate,
            row=0, style="Action.MyButton.TButton"))
        self.butts.append(btn_bar.addButton("Solve", cmd=self.doSolve, row=0,
            style="Action.MyButton.TButton"))
        self.butts.append(btn_bar.addButton("Check Entries",
            cmd=self.doCheckUser, row=1, style="Action.MyButton.TButton"))
        self.butts.append(btn_bar.addButton("Clear Entries",
            cmd=self.doClearUser, row=1, style="Action.MyButton.TButton"))
        self.butts.append(btn_bar.addButton("Exit", cmd=self.doExit,
            row=2, spn=2, style="Action.MyButton.TButton"))
        btn_bar.pack(fill="x")
        self.root.update_idletasks()
        maxh = self.parent.winfo_height() * .9
        while self.root.winfo_reqheight() < maxh:
            self.font_info["size"] += 1
            self.default_font.configure(size=self.font_info["size"])
            self.bold_font.configure(size=self.font_info["size"])
            self.root.update_idletasks()

    def doLoad(self, grid):
        for r in range(9):
            for c in range(9):
                val = int(grid[r][c])
                cell = self.cells[r][c]
                cell.config(state="normal")
                cell.delete(0, "end")
                if val != 0:
                    cell.insert(0, str(val))
                    cell.config(style="Given.TEntry", state="readonly",
                        takefocus=False)
                    self.given_mask[r][c] = True
                else:
                    cell.config(style="Play.TEntry", state="normal",
                        validate="key")
                    self.given_mask[r][c] = False

    def doEntry(self, *event):
        self.root.focus_force()
        total = 0
        for r in range(9):
            for c in range(9):
                val = self.cells[r][c].get().strip()
                if val:
                    total += int(val)
        if total == 405:
            end = datetime.now()
            dif = end - self.start
            sec = int(dif.total_seconds())
            mns = int(dif.total_seconds() // 60)
            sec = sec - (mns * 60)
            showInfo(self.master, "Solved", "      Well Done!\n\n"\
                    f"Your playing time is {mns}:{sec:02d}")
            self.doClearAll()
        elif self.autochk:
            if self.doSolve(True):
                event[0].configure(style="Error.TEntry")
                event[0].selection_range(0, "end")
                event[0].focus_force()
            else:
                event[0].configure(style="Play.TEntry")
                self.root.focus_force()

    def doCheckUser(self):
        self.doSolve(True)

    def doClearUser(self):
        for r in range(9):
            for c in range(9):
                if not self.given_mask[r][c]:
                    self.cells[r][c].delete(0, "end")

    def doReadGrid(self) -> list[list[int]]:
        grid = []
        for r in range(9):
            row = []
            for c in range(9):
                txt = self.cells[r][c].get().strip()
                row.append(int(txt) if txt.isdigit() else 0)
            grid.append(row)
        return grid

    def doSolve(self, check=False):
        error = False
        grid = self.doReadGrid()
        if not self.doIsBoardValid(grid):
            if check and self.autochk:
                mess = "This number is a duplicated in a row, column or box."
            else:
                mess = "There are duplicate numbers in rows, columns or boxes."
            showWarning(self.master, "Invalid Board", mess)
            error = True
        elif self.doBackTrack(grid):
            for r in range(9):
                for c in range(9):
                    if not check and not self.given_mask[r][c]:
                        self.cells[r][c].delete(0, "end")
                        self.cells[r][c].insert(0, str(grid[r][c]))
        else:
            showInfo(self.master, "No Solution",
                "This configuration has no valid solution.")
            error = True
        if check:
            if error and self.autochk:
                return error
            if not error and not self.autochk:
                showInfo(self.master, "Checked", "All OK")
        self.root.focus_force()

    @staticmethod
    def doIsValid(grid: list[list[int]], row: int, col: int, num: int) -> bool:
        if any(grid[row][c] == num for c in range(9)):
            return False
        if any(grid[r][col] == num for r in range(9)):
            return False
        br, bc = (row // 3) * 3, (col // 3) * 3
        for r in range(br, br + 3):
            for c in range(bc, bc + 3):
                if grid[r][c] == num:
                    return False
        return True

    def doIsBoardValid(self, grid: list[list[int]]) -> bool:
        for r in range(9):
            for c in range(9):
                val = grid[r][c]
                if val != 0:
                    grid[r][c] = 0
                    valid = self.doIsValid(grid, r, c, val)
                    grid[r][c] = val
                    if not valid:
                        return False
        return True

    def doBackTrack(self, grid: list[list[int]]) -> bool:
        for r in range(9):
            for c in range(9):
                if grid[r][c] == 0:
                    for num in range(1, 10):
                        if self.doIsValid(grid, r, c, num):
                            grid[r][c] = num
                            if self.doBackTrack(grid):
                                return True
                            grid[r][c] = 0
                    return False
        return True

    def doGenerate(self, holes=45):
        def doIsValid(board, row, col, num):
            # Check row and column
            for i in range(9):
                if board[row][i] == num or board[i][col] == num:
                    return False
            # Check 3x3 subgrid
            start_row, start_col = (row // 3) * 3, (col // 3) * 3
            for r in range(start_row, start_row + 3):
                for c in range(start_col, start_col + 3):
                    if board[r][c] == num:
                        return False
            return True

        def doFillBoard(board):
            for row in range(9):
                for col in range(9):
                    if board[row][col] == 0:
                        nums = list(range(1, 10))
                        random.shuffle(nums)
                        for num in nums:
                            if doIsValid(board, row, col, num):
                                board[row][col] = num
                                if doFillBoard(board):
                                    return True
                                board[row][col] = 0
                        return False
            return True

        def doCountSolutions(board, limit=2):
            for row in range(9):
                for col in range(9):
                    if board[row][col] == 0:
                        count = 0
                        for num in range(1, 10):
                            if doIsValid(board, row, col, num):
                                board[row][col] = num
                                count += doCountSolutions(board, limit)
                                board[row][col] = 0
                                if count >= limit:
                                    return count
                        return count
            return 1

        def doNewExit():
            root.destroy()

        self.doClearAll()
        for but in self.butts:
            but.configure(state="disabled")
        root = tk.Toplevel(self.root)
        root.title("New Game")
        root.attributes("-topmost", True)
        root.columnconfigure(0, weight=1)
        root.columnconfigure(1, weight=1)
        root.columnconfigure(2, weight=1)
        root.rowconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)
        root.rowconfigure(2, weight=1)
        # Shared variables with a default selection
        ops1 = tk.StringVar(value="Simple")
        ops2 = tk.StringVar(value="Manual")
        opt1 = ["Simple", "Medium", "Hard"]
        opt2 = ["Manual", "Auto"]
        lab = MyLabel(root, text="Game Level", style="New.TLabel")
        lab.grid(row=0, padx=1, pady=1)
        lab = MyLabel(root, text="Check Game", style="New.TLabel")
        lab.grid(row=1, padx=1, pady=1)
        for col, text in enumerate(opt1):
            rb = ttk.Radiobutton(root, text=text, value=text, variable=ops1,
                style="New.TRadiobutton")
            rb.grid(row=0, column=col+1, padx=1, pady=1, sticky="w")
        for col, text in enumerate(opt2):
            rb = ttk.Radiobutton(root, text=text, value=text, variable=ops2,
                style="New.TRadiobutton")
            rb.grid(row=1, column=col+1, padx=1, pady=1, sticky="w")
        but = ttk.Button(root, text="Continue", command=doNewExit,
            style="Action.MyButton.TButton")
        but.grid(row=2, column=1, columnspan=2, pady=(1, 1), sticky="ew")
        placeWindow(root, self.root)
        root.after(10, root.grab_set())
        root.wait_window()
        if ops1.get() == "Simple":
            holes = 30
        elif ops1.get() == "Medium":
            holes = 40
        else:
            holes = 50
        if ops2.get() == "Manual":
            self.autochk = False
        else:
            self.autochk = True
        for num, but in enumerate(self.butts):
            if self.autochk and num in (2, 3):
                continue
            but.configure(state="normal")
        # 1. Generate a complete valid board
        solution = [[0] * 9 for _ in range(9)]
        doFillBoard(solution)
        puzzle = copy.deepcopy(solution)
        # 2. Shuffle and remove clues while keeping 1 unique solution
        cells = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(cells)
        removed = 0
        for r, c in cells:
            if removed >= holes:
                break
            backup = puzzle[r][c]
            puzzle[r][c] = 0
            # Ensure the puzzle still has strictly one solution
            if doCountSolutions(copy.deepcopy(puzzle)) != 1:
                puzzle[r][c] = backup
            else:
                removed += 1
        SAMPLE_PUZZLE = []
        for b in puzzle:
            lin = ""
            for c in b:
                lin += str(c)
            SAMPLE_PUZZLE.append(lin)
        self.doLoad(SAMPLE_PUZZLE)
        self.root.update_idletasks()
        self.start = datetime.now()
        self.root.focus_force()

    def doClearAll(self):
        for r in range(9):
            for c in range(9):
                cell = self.cells[r][c]
                cell.config(state="normal", style="Play.TEntry")
                cell.delete(0, "end")
                self.given_mask[r][c] = False

    def doExit(self, widget=None):
        if self.parent:
            self.root.destroy()
        else:
            self.root.quit()

if __name__ == "__main__":
    SudokuApp()
