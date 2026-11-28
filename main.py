"""M-edits: simple video editor. Run:  python main.py"""
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import editor
import media
import spotify_helper
from filters import FILTERS
from lyrics_styles import STYLES

SAMPLE = "[00:01.0] First line of the song\n[00:05.0] Second line here\n00:09-00:13 Or use explicit times"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("M-edits")
        self.geometry("780x900")
        self.media = []
        self.audio = None
        self.tracks = []
        pad = dict(padx=10, pady=4, sticky="we")
        self.columnconfigure(1, weight=1)

        ttk.Button(self, text="1. Add photos / videos", command=self.add_media).grid(row=0, column=0, **pad)
        mf = ttk.Frame(self); mf.grid(row=0, column=1, **pad); mf.columnconfigure(0, weight=1)
        self.mlist = tk.Listbox(mf, height=5); self.mlist.grid(row=0, column=0, rowspan=4, sticky="we")
        ttk.Button(mf, text="Remove", command=self.rm_media).grid(row=0, column=1, padx=4)
        ttk.Button(mf, text="Up", command=lambda: self.move(-1)).grid(row=1, column=1, padx=4)
        ttk.Button(mf, text="Down", command=lambda: self.move(1)).grid(row=2, column=1, padx=4)

        ttk.Label(self, text="Filter").grid(row=1, column=0, **pad)
        self.filter = ttk.Combobox(self, values=list(FILTERS), state="readonly")
        self.filter.set("None"); self.filter.grid(row=1, column=1, **pad)

        ttk.Label(self, text="Lyric style").grid(row=2, column=0, **pad)
        self.style = ttk.Combobox(self, values=list(STYLES), state="readonly")
        self.style.set("Classic White"); self.style.grid(row=2, column=1, **pad)

        ttk.Label(self, text="Text position").grid(row=3, column=0, **pad)
        self.pos = ttk.Combobox(self, values=["bottom", "center", "top"], state="readonly")
        self.pos.set("bottom"); self.pos.grid(row=3, column=1, **pad)

        ttk.Label(self, text="Lyrics / text\n(LRC or start-end)").grid(row=4, column=0, **pad)
        self.lyrics = tk.Text(self, height=8); self.lyrics.insert("1.0", SAMPLE)
        self.lyrics.grid(row=4, column=1, **pad)

        ttk.Label(self, text="Spotify search").grid(row=5, column=0, **pad)
        f = ttk.Frame(self); f.grid(row=5, column=1, **pad); f.columnconfigure(0, weight=1)
        self.q = ttk.Entry(f); self.q.grid(row=0, column=0, sticky="we")
        ttk.Button(f, text="Search", command=self.search).grid(row=0, column=1, padx=4)
        self.results = tk.Listbox(self, height=5)
        self.results.grid(row=6, column=1, **pad)
        self.results.bind("<<ListboxSelect>>", self.pick_track)

        ttk.Button(self, text="or Pick local audio", command=self.pick_audio).grid(row=7, column=0, **pad)
        self.a_lbl = ttk.Label(self, text="No song selected"); self.a_lbl.grid(row=7, column=1, **pad)

        ttk.Label(self, text="Music volume").grid(row=8, column=0, **pad)
        self.vol = tk.Scale(self, from_=0, to=2, resolution=0.1, orient="horizontal")
        self.vol.set(1.0); self.vol.grid(row=8, column=1, **pad)

        ttk.Label(self, text="Speed").grid(row=9, column=0, **pad)
        self.speed = tk.Scale(self, from_=0.25, to=3, resolution=0.25, orient="horizontal")
        self.speed.set(1.0); self.speed.grid(row=9, column=1, **pad)

        ttk.Label(self, text="Trim start / end (sec)").grid(row=10, column=0, **pad)
        f2 = ttk.Frame(self); f2.grid(row=10, column=1, **pad)
        self.t0 = ttk.Entry(f2, width=8); self.t0.insert(0, "0"); self.t0.pack(side="left")
        self.t1 = ttk.Entry(f2, width=8); self.t1.pack(side="left", padx=8)

        self.keep = tk.BooleanVar(value=True)
        ttk.Checkbutton(self, text="Keep original video audio", variable=self.keep).grid(row=11, column=1, **pad)

        ttk.Label(self, text="Canvas size").grid(row=14, column=0, **pad)
        self.canvas = ttk.Combobox(self, values=list(media.CANVASES), state="readonly")
        self.canvas.set(list(media.CANVASES)[0]); self.canvas.grid(row=14, column=1, **pad)
        ttk.Label(self, text="Seconds per photo").grid(row=15, column=0, **pad)
        self.psec = tk.Scale(self, from_=1, to=10, resolution=0.5, orient="horizontal")
        self.psec.set(3); self.psec.grid(row=15, column=1, **pad)
        self.fade = tk.BooleanVar(value=True)
        ttk.Checkbutton(self, text="Fade between clips", variable=self.fade).grid(row=16, column=1, **pad)

        ttk.Button(self, text="2. Export video", command=self.export).grid(row=12, column=0, columnspan=2, padx=10, pady=12, sticky="we")
        self.status = ttk.Label(self, text="Ready"); self.status.grid(row=13, column=0, columnspan=2)

    def add_media(self):
        ps = filedialog.askopenfilenames(filetypes=media.dialog_filetypes())
        for p in ps:
            if media.kind(p):
                self.media.append(p); self.mlist.insert("end", f"[{media.kind(p)}] " + p.replace("\\", "/").split("/")[-1])

    def rm_media(self):
        for i in reversed(self.mlist.curselection()):
            self.mlist.delete(i); self.media.pop(i)

    def move(self, d):
        sel = self.mlist.curselection()
        if not sel: return
        i, j = sel[0], sel[0] + d
        if not 0 <= j < len(self.media): return
        self.media[i], self.media[j] = self.media[j], self.media[i]
        txt = self.mlist.get(i); self.mlist.delete(i); self.mlist.insert(j, txt)
        self.mlist.selection_set(j)

    def pick_audio(self):
        p = filedialog.askopenfilename(filetypes=[("Audio", "*.mp3 *.wav *.m4a *.aac *.ogg")])
        if p: self.audio = p; self.a_lbl.config(text=p.split("/")[-1])

    def search(self):
        try:
            self.tracks = spotify_helper.search(self.q.get())
        except Exception as e:
            return messagebox.showerror("Spotify", str(e))
        self.results.delete(0, "end")
        for t in self.tracks:
            self.results.insert("end", t["label"] + ("" if t["preview_url"] else "  (no preview)"))

    def pick_track(self, _):
        sel = self.results.curselection()
        if not sel: return
        t = self.tracks[sel[0]]
        try:
            self.audio = spotify_helper.download_preview(t["preview_url"])
            self.a_lbl.config(text=t["label"] + " (30s preview)")
        except Exception as e:
            messagebox.showwarning("Spotify", str(e))

    def export(self):
        if not self.media: return messagebox.showwarning("M-edits", "Add at least one photo or video.")
        out = filedialog.asksaveasfilename(defaultextension=".mp4", filetypes=[("MP4", "*.mp4")])
        if not out: return
        t1 = self.t1.get().strip()
        kw = dict(media_paths=list(self.media), out_path=out, canvas=self.canvas.get(),
                  photo_seconds=self.psec.get(), fade=self.fade.get(), filter_name=self.filter.get(),
                  lyrics_raw=self.lyrics.get("1.0", "end"), style=self.style.get(),
                  audio_path=self.audio, music_volume=self.vol.get(),
                  keep_original_audio=self.keep.get(), trim_start=float(self.t0.get() or 0),
                  trim_end=float(t1) if t1 else None, speed=self.speed.get(), position=self.pos.get())
        self.status.config(text="Exporting... please wait")
        def run():
            try:
                editor.build(**kw)
                self.after(0, lambda: self.status.config(text="Done: " + out))
            except Exception as e:
                self.after(0, lambda: (self.status.config(text="Error"), messagebox.showerror("Export failed", str(e))))
        threading.Thread(target=run, daemon=True).start()


if __name__ == "__main__":
    App().mainloop()
