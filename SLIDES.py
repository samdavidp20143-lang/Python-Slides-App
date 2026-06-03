import tkinter as tk
from tkinter import filedialog, simpledialog, colorchooser
from PIL import Image, ImageTk
import json

class SlidesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SamSlides Ultimate")

        self.slides = [{"objects": [], "bg": "white"}]
        self.current = 0
        self.selected = None
        self.images = []

        # LEFT PANEL (slide list)
        self.sidebar = tk.Frame(root, width=120, bg="#ddd")
        self.sidebar.pack(side="left", fill="y")

        self.slide_list = tk.Listbox(self.sidebar)
        self.slide_list.pack(fill="both", expand=True)
        self.slide_list.bind("<<ListboxSelect>>", self.select_slide)

        tk.Button(self.sidebar, text="+ Slide", command=self.new_slide).pack(fill="x")
        tk.Button(self.sidebar, text="- Delete", command=self.delete_slide).pack(fill="x")

        # TOP BAR
        top = tk.Frame(root)
        top.pack(fill="x")

        tk.Button(top, text="Text", command=self.add_text).pack(side="left")
        tk.Button(top, text="Box", command=self.add_box).pack(side="left")
        tk.Button(top, text="Image", command=self.add_image).pack(side="left")
        tk.Button(top, text="Color", command=self.change_color).pack(side="left")
        tk.Button(top, text="BG", command=self.change_bg).pack(side="left")
        tk.Button(top, text="Present", command=self.present).pack(side="left")
        tk.Button(top, text="Save", command=self.save).pack(side="left")
        tk.Button(top, text="Open", command=self.open).pack(side="left")

        # CANVAS
        self.canvas = tk.Canvas(root, bg="white", width=900, height=500)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Button-1>", self.select)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<Double-1>", self.edit_text)

        self.update_slide_list()
        self.draw()

    # ---------- SLIDES ----------
    def new_slide(self):
        self.slides.append({"objects": [], "bg": "white"})
        self.update_slide_list()

    def delete_slide(self):
        if len(self.slides) > 1:
            self.slides.pop(self.current)
            self.current = max(0, self.current-1)
            self.update_slide_list()
            self.draw()

    def update_slide_list(self):
        self.slide_list.delete(0, tk.END)
        for i in range(len(self.slides)):
            self.slide_list.insert(tk.END, f"Slide {i+1}")
        self.slide_list.select_set(self.current)

    def select_slide(self, event):
        sel = self.slide_list.curselection()
        if sel:
            self.current = sel[0]
            self.draw()

    # ---------- OBJECTS ----------
    def add_text(self):
        t = simpledialog.askstring("Text", "Enter text:")
        if t:
            self.slides[self.current]["objects"].append({
                "type": "text", "x": 200, "y": 200,
                "text": t, "color": "black", "size": 24
            })
            self.draw()

    def add_box(self):
        self.slides[self.current]["objects"].append({
            "type": "box", "x": 250, "y": 250,
            "w": 120, "h": 80, "color": "blue"
        })
        self.draw()

    def add_image(self):
        path = filedialog.askopenfilename()
        if path:
            img = Image.open(path).resize((150, 100))
            img_tk = ImageTk.PhotoImage(img)
            self.images.append(img_tk)

            self.slides[self.current]["objects"].append({
                "type": "image", "x": 300, "y": 300,
                "img": img_tk
            })
            self.draw()

    # ---------- DRAW ----------
    def draw(self):
        self.canvas.delete("all")
        slide = self.slides[self.current]
        self.canvas.config(bg=slide["bg"])

        for obj in slide["objects"]:
            if obj["type"] == "text":
                obj["id"] = self.canvas.create_text(
                    obj["x"], obj["y"],
                    text=obj["text"],
                    fill=obj["color"],
                    font=("Arial", obj["size"])
                )
            elif obj["type"] == "box":
                obj["id"] = self.canvas.create_rectangle(
                    obj["x"], obj["y"],
                    obj["x"]+obj["w"], obj["y"]+obj["h"],
                    fill=obj["color"]
                )
            elif obj["type"] == "image":
                obj["id"] = self.canvas.create_image(
                    obj["x"], obj["y"],
                    image=obj["img"]
                )

    # ---------- INTERACTION ----------
    def select(self, event):
        self.selected = None
        for obj in self.slides[self.current]["objects"]:
            if "id" in obj:
                coords = self.canvas.coords(obj["id"])
                if abs(coords[0]-event.x) < 50 and abs(coords[1]-event.y) < 50:
                    self.selected = obj

    def drag(self, event):
        if self.selected:
            self.selected["x"] = event.x
            self.selected["y"] = event.y
            self.draw()

    def edit_text(self, event):
        if self.selected and self.selected["type"] == "text":
            new = simpledialog.askstring("Edit", "New text:", initialvalue=self.selected["text"])
            if new:
                self.selected["text"] = new
                self.draw()

    def change_color(self):
        if self.selected:
            c = colorchooser.askcolor()[1]
            if c:
                self.selected["color"] = c
                self.draw()

    def change_bg(self):
        c = colorchooser.askcolor()[1]
        if c:
            self.slides[self.current]["bg"] = c
            self.draw()

    # ---------- PRESENT ----------
    def present(self):
        win = tk.Toplevel(self.root)
        win.attributes("-fullscreen", True)
        canvas = tk.Canvas(win)
        canvas.pack(fill="both", expand=True)

        i = 0

        def show():
            canvas.delete("all")
            slide = self.slides[i]
            canvas.config(bg=slide["bg"])

            for obj in slide["objects"]:
                if obj["type"] == "text":
                    canvas.create_text(600, 300,
                        text=obj["text"], fill=obj["color"],
                        font=("Arial", 40))
                elif obj["type"] == "box":
                    canvas.create_rectangle(obj["x"], obj["y"],
                        obj["x"]+obj["w"], obj["y"]+obj["h"],
                        fill=obj["color"])
                elif obj["type"] == "image":
                    canvas.create_image(obj["x"], obj["y"], image=obj["img"])

        show()

        def next_slide(e):
            nonlocal i
            if i < len(self.slides)-1:
                i += 1
                show()

        win.bind("<Right>", next_slide)
        win.bind("<Escape>", lambda e: win.destroy())

    # ---------- SAVE / LOAD ----------
    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".json")
        if path:
            # remove image objects (not serializable)
            data = []
            for slide in self.slides:
                objs = []
                for o in slide["objects"]:
                    if o["type"] != "image":
                        objs.append(o)
                data.append({"bg": slide["bg"], "objects": objs})

            with open(path, "w") as f:
                json.dump(data, f)

    def open(self):
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if path:
            with open(path, "r") as f:
                self.slides = json.load(f)
            self.current = 0
            self.update_slide_list()
            self.draw()

# RUN
root = tk.Tk()
app = SlidesApp(root)
root.mainloop()
