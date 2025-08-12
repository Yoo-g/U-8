# # pip install mysql-connector-python
# import mysql.connector as mc
# from tkinter import *
# from tkinter import ttk
#
# conn = mc.connect(host="127.0.0.1", user="root", password="0717", database="toy_proj")
#
# def load_customers():
#     cur = conn.cursor(dictionary=True)
#     cur.execute("""
#       SELECT c.customer_id, c.name, c.phone,
#              COALESCE(SUM(p.amount),0) AS total_spent
#       FROM crm_customer c
#       LEFT JOIN crm_visit v   ON v.customer_id = c.customer_id
#       LEFT JOIN crm_payment p ON p.visit_id    = v.visit_id
#       GROUP BY c.customer_id, c.name, c.phone
#       ORDER BY c.name
#     """)
#     rows = cur.fetchall(); cur.close()
#
#     tree.delete(*tree.get_children())
#     for r in rows:
#         tree.insert("", "end", values=(r["customer_id"], r["name"], r["phone"] or "", r["total_spent"]))
#
# root = Tk(); root.title("Salon CRM (toy_proj)")
# cols = ("ID","이름","연락처","누적금액")
# tree = ttk.Treeview(root, columns=cols, show="headings", height=18)
# for c in cols: tree.heading(c, text=c); tree.column(c, width=120, anchor="center")
# tree.pack(fill=BOTH, expand=True, padx=10, pady=10)
#
# Button(root, text="고객 불러오기", command=load_customers).pack(pady=(0,10))
# root.mainloop()

# -- 여기서 부터
# import mysql.connector as mc
# from tkinter import *
# from tkinter import ttk, messagebox, simpledialog
#
# # DB 연결
# conn = mc.connect(
#     host="127.0.0.1",
#     user="root",
#     password="0717",
#     database="toy_proj"
# )
#
# # ----------------- 메인 화면 -----------------
# def open_customer_menu():
#     cust_win = Toplevel(root)
#     cust_win.title("고객관리")
#     Button(cust_win, text="등록", width=20, command=lambda: open_customer_register(cust_win)).pack(pady=10)
#     Button(cust_win, text="목록조회", width=20, command=lambda: open_customer_list(cust_win, mode="view")).pack(pady=10)
#     Button(cust_win, text="수정/삭제", width=20, command=lambda: open_customer_list(cust_win, mode="edit")).pack(pady=10)
#
# # ----------------- 등록 화면 -----------------
# def open_customer_register(parent):
#     win = Toplevel(parent)
#     win.title("고객 등록")
#     vars = {k: StringVar() for k in ["name","phone","birthdate","gender","memo"]}
#
#     form = [
#         ("이름", "name"), ("연락처", "phone"), ("생년월일(YYYY-MM-DD)", "birthdate"),
#         ("성별(M/F/U)", "gender"), ("메모", "memo")
#     ]
#     for i,(label,key) in enumerate(form):
#         Label(win, text=label).grid(row=i, column=0, pady=5, sticky="e")
#         Entry(win, textvariable=vars[key], width=30).grid(row=i, column=1, pady=5)
#
#     def save_customer():
#         cur = conn.cursor()
#         sql = """INSERT INTO crm_customer(name, phone, birthdate, gender, memo)
#                  VALUES (%s, %s, %s, %s, %s)"""
#         cur.execute(sql, (
#             vars["name"].get(), vars["phone"].get(), vars["birthdate"].get() or None,
#             vars["gender"].get() or 'U', vars["memo"].get()
#         ))
#         conn.commit()
#         cur.close()
#         messagebox.showinfo("완료", "고객이 등록되었습니다.")
#         win.destroy()
#
#     Button(win, text="저장", command=save_customer).grid(row=len(form), columnspan=2, pady=10)
#
# # ----------------- 목록/수정/삭제 화면 -----------------
# def open_customer_list(parent, mode="view"):
#     win = Toplevel(parent)
#     win.title("고객 목록")
#     search_var = StringVar()
#
#     def load_customers(keyword=""):
#         cur = conn.cursor(dictionary=True)
#         sql = """SELECT customer_id, name, phone, birthdate, gender, memo
#                  FROM crm_customer
#                  WHERE name LIKE %s OR phone LIKE %s OR birthdate LIKE %s
#                  ORDER BY name"""
#         like_kw = f"%{keyword}%"
#         cur.execute(sql, (like_kw, like_kw, like_kw))
#         rows = cur.fetchall()
#         cur.close()
#
#         tree.delete(*tree.get_children())
#         for r in rows:
#             tree.insert("", "end", values=(r["customer_id"], r["name"], r["phone"], r["birthdate"], r["gender"], r["memo"]))
#
#     def on_search():
#         load_customers(search_var.get())
#
#     def on_select(event):
#         if mode == "edit":
#             item = tree.selection()
#             if not item: return
#             cust_id = tree.item(item[0])["values"][0]
#             edit_or_delete_customer(cust_id)
#
#     # 검색창 + 돋보기 버튼
#     top_frame = Frame(win)
#     top_frame.pack(fill="x", pady=5)
#     Entry(top_frame, textvariable=search_var, width=30).pack(side="left", padx=5)
#     Button(top_frame, text="🔍", command=on_search).pack(side="left")
#
#     # 고객 목록
#     cols = ("ID","이름","연락처","생일","성별","메모")
#     tree = ttk.Treeview(win, columns=cols, show="headings")
#     for c in cols:
#         tree.heading(c, text=c)
#         tree.column(c, anchor="center", width=100)
#     tree.pack(fill=BOTH, expand=True)
#     load_customers()
#
#     if mode == "edit":
#         tree.bind("<Double-1>", on_select)
#
# # ----------------- 수정/삭제 팝업 -----------------
# def edit_or_delete_customer(cust_id):
#     pop = Toplevel(root)
#     pop.title("수정 / 삭제")
#     Label(pop, text="수정 or 삭제 버튼을 누르세요").pack(pady=10)
#
#     def do_edit():
#         edit_win = Toplevel(pop)
#         edit_win.title("고객 수정")
#         cur = conn.cursor(dictionary=True)
#         cur.execute("SELECT * FROM crm_customer WHERE customer_id=%s", (cust_id,))
#         data = cur.fetchone()
#         cur.close()
#
#         vars = {k: StringVar(value=data[k]) for k in ["name","phone","birthdate","gender","memo"]}
#
#         form = [
#             ("이름", "name"), ("연락처", "phone"), ("생년월일", "birthdate"),
#             ("성별", "gender"), ("메모", "memo")
#         ]
#         for i,(label,key) in enumerate(form):
#             Label(edit_win, text=label).grid(row=i, column=0, pady=5, sticky="e")
#             Entry(edit_win, textvariable=vars[key], width=30).grid(row=i, column=1, pady=5)
#
#         def save_changes():
#             cur2 = conn.cursor()
#             sql = """UPDATE crm_customer
#                      SET name=%s, phone=%s, birthdate=%s, gender=%s, memo=%s
#                      WHERE customer_id=%s"""
#             cur2.execute(sql, (
#                 vars["name"].get(), vars["phone"].get(), vars["birthdate"].get() or None,
#                 vars["gender"].get() or 'U', vars["memo"].get(), cust_id
#             ))
#             conn.commit()
#             cur2.close()
#             messagebox.showinfo("완료", "고객 정보가 수정되었습니다.")
#             edit_win.destroy()
#             pop.destroy()
#
#         Button(edit_win, text="저장", command=save_changes).grid(row=len(form), columnspan=2, pady=10)
#
#     def do_delete():
#         if messagebox.askyesno("확인", "정말로 삭제하시겠습니까?"):
#             cur = conn.cursor()
#             cur.execute("DELETE FROM crm_customer WHERE customer_id=%s", (cust_id,))
#             conn.commit()
#             cur.close()
#             messagebox.showinfo("완료", "삭제되었습니다.")
#             pop.destroy()
#
#     Button(pop, text="수정", command=do_edit).pack(side="left", padx=20, pady=10)
#     Button(pop, text="삭제", command=do_delete).pack(side="left", padx=20, pady=10)
#
# # ----------------- 메인 윈도우 -----------------
# root = Tk()
# root.title("고객 CRM 프로그램")
#
# # 정사각형 창 크기
# win_size = 500
# root.geometry(f"{win_size}x{win_size}")
#
# # 그리드 비율 균등 설정 (2x2 버튼 레이아웃)
# for i in range(2):
#     root.grid_rowconfigure(i, weight=1, uniform="row")
#     root.grid_columnconfigure(i, weight=1, uniform="col")
#
# btn_width = 12
# btn_height = 6
#
# # 첫 화면 버튼 (이모지+텍스트)
# btn1 = Button(root, text="👤\n고객관리", width=btn_width, height=btn_height, command=open_customer_menu)
# btn2 = Button(root, text="📅\n방문기록", width=btn_width, height=btn_height)
# btn3 = Button(root, text="📊\n통계기능", width=btn_width, height=btn_height)
# btn4 = Button(root, text="⚙️\n기타기능", width=btn_width, height=btn_height)
#
# btn1.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
# btn2.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
# btn3.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
# btn4.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
#
# root.mainloop() -- 여기까지
#
#
# from tkinter import *
# from PIL import Image, ImageTk  # pip install pillow
#
# root = Tk()
# root.title("고객 CRM 프로그램")
#
# win_size = 500
# root.geometry(f"{win_size}x{win_size}")
#
# # 2x2 균등 레이아웃
# for i in range(2):
#     root.grid_rowconfigure(i, weight=1, uniform="row")
#     root.grid_columnconfigure(i, weight=1, uniform="col")
#
# # 이미지 불러오기 + 크기 조정
# def load_icon(path, size=(64, 64)):
#     img = Image.open(path).resize(size, Image.LANCZOS)
#     return ImageTk.PhotoImage(img)
#
# icon_customer = load_icon("C:/Users/Admin/Desktop/수업/2.Toy_proj/0811/고객.png")
# icon_visit    = load_icon("C:/Users/Admin/Desktop/수업/2.Toy_proj/0811/방문기록.png")
# icon_stats    = load_icon("C:/Users/Admin/Desktop/수업/2.Toy_proj/0811/통계.png")
# icon_other    = load_icon("C:/Users/Admin/Desktop/수업/2.Toy_proj/0811/기타.png")
#
# # 버튼 생성 (아이콘 + 텍스트)
# btn1 = Button(root, text="고객관리", image=icon_customer, compound="top", command=open_customer_menu)
# btn2 = Button(root, text="방문기록", image=icon_visit, compound="top", command=open_visit_menu)
# btn3 = Button(root, text="통계기능", image=icon_stats, compound="top", command=open_stats_menu)
# btn4 = Button(root, text="기타기능", image=icon_other, compound="top", command=open_other_menu)
#
# # 균등 배치
# btn1.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
# btn2.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
# btn3.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
# btn4.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
#
# root.mainloop()





# pip install mysql-connector-python pillow
import mysql.connector as mc
from tkinter import *
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from PIL import Image, ImageTk
import csv

# ===================== DB 연결 =====================
conn = mc.connect(
    host="127.0.0.1",
    user="root",
    password="0717",
    database="toy_proj"
)

# 공용 유틸
def q_all(sql, params=None, dictcur=True):
    cur = conn.cursor(dictionary=dictcur)
    cur.execute(sql, params or ())
    rows = cur.fetchall()
    cur.close()
    return rows

def q_exec(sql, params=None):
    cur = conn.cursor()
    cur.execute(sql, params or ())
    conn.commit()
    last_id = cur.lastrowid
    cur.close()
    return last_id

# ===================== 아이콘 로더(선택) =====================
def load_icon_or_none(path, size=(64,64)):
    try:
        img = Image.open(path).resize(size, Image.LANCZOS)
        return ImageTk.PhotoImage(img)
    except Exception:
        return None

# ===================== 고객관리 =====================
def open_customer_menu():
    win = Toplevel(root)
    win.title("고객관리")
    Button(win, text="등록", width=20, command=lambda: open_customer_register(win)).pack(pady=10)
    Button(win, text="목록조회", width=20, command=lambda: open_customer_list(win, mode="view")).pack(pady=10)
    Button(win, text="수정/삭제", width=20, command=lambda: open_customer_list(win, mode="edit")).pack(pady=10)

def open_customer_register(parent):
    win = Toplevel(parent); win.title("고객 등록")
    vars = {k:StringVar() for k in ["name","phone","birthdate","gender","memo"]}
    form = [("이름","name"),("연락처(000-0000-0000)","phone"),("생년월일(YYYY-MM-DD)","birthdate"),("성별(M/F/U)","gender"),("메모","memo")]
    for i,(lbl,key) in enumerate(form):
        Label(win, text=lbl).grid(row=i, column=0, pady=5, sticky="e")
        Entry(win, textvariable=vars[key], width=30).grid(row=i, column=1, pady=5)

    def save():
        sql = """INSERT INTO crm_customer(name,phone,birthdate,gender,memo)
                 VALUES (%s,%s,%s,%s,%s)"""
        q_exec(sql, (vars["name"].get(), vars["phone"].get(), vars["birthdate"].get() or None,
                     vars["gender"].get() or "U", vars["memo"].get()))
        messagebox.showinfo("완료","등록되었습니다.")
        win.destroy()
    Button(win, text="저장", command=save).grid(row=len(form), columnspan=2, pady=10)

def open_customer_list(parent, mode="view"):
    win = Toplevel(parent); win.title(f"고객 목록 ({'조회' if mode=='view' else '수정/삭제'})")
    key = StringVar()

    top = Frame(win); top.pack(fill="x", pady=6)
    Entry(top, textvariable=key, width=30).pack(side="left", padx=4)
    Button(top, text="🔍", command=lambda: load(key.get())).pack(side="left")

    cols = ("ID","이름","연락처","생일","성별","메모","첫방문","마지막")
    tree = ttk.Treeview(win, columns=cols, show="headings", height=16)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=110 if c!="메모" else 200, anchor="center")
    tree.column("ID", width=60)
    tree.pack(fill=BOTH, expand=True, padx=6, pady=6)

    def load(keyword=""):
        like = f"%{keyword}%"
        rows = q_all("""
          SELECT customer_id, name, phone, birthdate, gender, memo, first_visit_date, last_visit_date
          FROM crm_customer
          WHERE name LIKE %s OR phone LIKE %s OR COALESCE(DATE_FORMAT(birthdate,'%Y-%m-%d'),'') LIKE %s
          ORDER BY COALESCE(last_visit_date,'1970-01-01') DESC, name
        """, (like, like, like))
        tree.delete(*tree.get_children())
        for r in rows:
            tree.insert("", "end", values=(
                r["customer_id"], r["name"], r["phone"] or "",
                r["birthdate"] or "", r["gender"] or "U", r["memo"] or "",
                r["first_visit_date"] or "", r["last_visit_date"] or ""
            ))
    load()

    def on_dbl(_):
        if mode != "edit": return
        sel = tree.selection()
        if not sel: return
        cid = tree.item(sel[0])["values"][0]
        edit_or_delete_customer(cid)
    if mode == "edit":
        tree.bind("<Double-1>", on_dbl)

def edit_or_delete_customer(customer_id):
    pop = Toplevel(root); pop.title("수정 / 삭제")
    Label(pop, text="<수정 or 삭제 버튼을 누르세요.>").pack(padx=16, pady=12)

    def do_edit():
        win = Toplevel(pop); win.title("고객 수정")
        row = q_all("SELECT * FROM crm_customer WHERE customer_id=%s", (customer_id,))
        if not row:
            messagebox.showerror("오류","고객을 찾을 수 없습니다."); win.destroy(); return
        r = row[0]
        vars = {
            "name":StringVar(value=r["name"]),
            "phone":StringVar(value=r["phone"] or ""),
            "birthdate":StringVar(value=r["birthdate"] or ""),
            "gender":StringVar(value=r["gender"] or "U"),
            "memo":StringVar(value=r["memo"] or "")
        }
        form=[("이름","name"),("연락처","phone"),("생년월일","birthdate"),("성별","gender"),("메모","memo")]
        for i,(lbl,key) in enumerate(form):
            Label(win, text=lbl).grid(row=i, column=0, pady=5, sticky="e")
            Entry(win, textvariable=vars[key], width=30).grid(row=i, column=1, pady=5)
        def save():
            q_exec("""UPDATE crm_customer
                      SET name=%s, phone=%s, birthdate=%s, gender=%s, memo=%s
                      WHERE customer_id=%s""",
                   (vars["name"].get(), vars["phone"].get(), vars["birthdate"].get() or None,
                    vars["gender"].get() or "U", vars["memo"].get(), customer_id))
            messagebox.showinfo("완료","수정했습니다."); win.destroy(); pop.destroy()
        Button(win, text="저장", command=save).grid(row=len(form), columnspan=2, pady=10)

    def do_delete():
        if not messagebox.askyesno("확인","해당 고객의 데이터를 삭제하시겠습니까?"):
            return
        try:
            q_exec("DELETE FROM crm_customer WHERE customer_id=%s", (customer_id,))
            messagebox.showinfo("완료","삭제되었습니다.")
            pop.destroy()
        except mc.Error as e:
            messagebox.showerror("삭제 실패", f"방문 기록이 있어 삭제할 수 없습니다.\n\n{e}")

    Button(pop, text="수정", width=12, command=do_edit).pack(side="left", padx=16, pady=12)
    Button(pop, text="삭제", width=12, command=do_delete).pack(side="left", padx=16, pady=12)

# ===================== 방문기록 =====================
def open_visit_menu():
    win = Toplevel(root); win.title("방문기록")
    Button(win, text="방문 등록", width=20, command=lambda: register_visit(win)).pack(pady=10)
    Button(win, text="방문 목록", width=20, command=lambda: visit_list(win)).pack(pady=10)

def get_services(active_only=True):
    if active_only:
        return q_all("SELECT service_id, service_name, base_price FROM crm_service WHERE is_active=1 ORDER BY service_name")
    return q_all("SELECT service_id, service_name, base_price, is_active FROM crm_service ORDER BY is_active DESC, service_name")

def register_visit(parent):
    win = Toplevel(parent); win.title("방문 등록")
    # 상단: 고객 찾기
    key = StringVar()
    Label(win, text="고객 검색(이름/연락처):").grid(row=0, column=0, sticky="e", padx=4, pady=4)
    Entry(win, textvariable=key, width=24).grid(row=0, column=1, padx=4, pady=4)
    cust_box = ttk.Combobox(win, width=40, state="readonly")
    cust_box.grid(row=0, column=2, padx=4, pady=4)

    def search_customer():
        kw = f"%{key.get()}%"
        rows = q_all("""SELECT customer_id, name, phone FROM crm_customer
                        WHERE name LIKE %s OR phone LIKE %s
                        ORDER BY name""", (kw, kw))
        items = [f'{r["customer_id"]} | {r["name"]} ({r["phone"] or "-"})' for r in rows]
        cust_box["values"] = items
        if items: cust_box.current(0)
    Button(win, text="🔍", command=search_customer).grid(row=0, column=3, padx=4, pady=4)

    # 방문일시/비고
    visited_at = StringVar(value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    note = StringVar()
    Label(win, text="방문일시").grid(row=1, column=0, sticky="e", padx=4, pady=4)
    Entry(win, textvariable=visited_at, width=24).grid(row=1, column=1, padx=4, pady=4)
    Label(win, text="비고").grid(row=1, column=2, sticky="e", padx=4, pady=4)
    Entry(win, textvariable=note, width=28).grid(row=1, column=3, padx=4, pady=4)

    # 서비스 추가
    srv_rows = get_services()
    srv_box = ttk.Combobox(win, width=30, state="readonly",
                           values=[f'{r["service_name"]} ({r["base_price"]})' for r in srv_rows])
    if srv_rows: srv_box.current(0)
    qty_var = StringVar(value="1")
    price_var = StringVar(value=str(srv_rows[0]["base_price"] if srv_rows else "0"))

    def on_srv_sel(_=None):
        idx = srv_box.current()
        if idx >= 0:
            price_var.set(str(srv_rows[idx]["base_price"]))
    srv_box.bind("<<ComboboxSelected>>", on_srv_sel)

    Label(win, text="서비스").grid(row=2, column=0, sticky="e", padx=4, pady=4)
    srv_box.grid(row=2, column=1, padx=4, pady=4)
    Label(win, text="수량").grid(row=2, column=2, sticky="e", padx=4, pady=4)
    Entry(win, textvariable=qty_var, width=6).grid(row=2, column=3, sticky="w", padx=4, pady=4)
    Label(win, text="단가").grid(row=2, column=3, sticky="e", padx=(90,4), pady=4)
    Entry(win, textvariable=price_var, width=10).grid(row=2, column=3, sticky="e", padx=(0,4), pady=4)

    items_tree = ttk.Treeview(win, columns=("서비스","수량","단가","금액"), show="headings", height=6)
    for c in ("서비스","수량","단가","금액"):
        items_tree.heading(c, text=c)
        items_tree.column(c, anchor="center", width=120)
    items_tree.grid(row=3, column=0, columnspan=4, padx=6, pady=6, sticky="nsew")

    selected_items = []  # (service_id, name, qty, unit_price)

    def add_item():
        if not srv_rows: return
        i = srv_box.current()
        s_id = srv_rows[i]["service_id"]
        s_name = srv_rows[i]["service_name"]
        try:
            q = int(qty_var.get())
            up = int(price_var.get())
        except:
            messagebox.showwarning("확인","수량/단가를 숫자로 입력하세요."); return
        selected_items.append((s_id, s_name, q, up))
        items_tree.insert("", "end", values=(s_name, q, up, q*up))
        update_total()

    Button(win, text="➕ 추가", command=add_item).grid(row=2, column=0, columnspan=4, sticky="e", padx=6)

    # 결제/합계
    method = StringVar(value="CARD")
    discount = StringVar(value="0")
    total_var = StringVar(value="0")
    Label(win, text="결제수단").grid(row=4, column=0, sticky="e", padx=4, pady=4)
    ttk.Combobox(win, values=["CASH","CARD","ETC"], state="readonly", textvariable=method, width=8).grid(row=4, column=1, sticky="w", padx=4)
    Label(win, text="할인").grid(row=4, column=2, sticky="e", padx=4, pady=4)
    Entry(win, textvariable=discount, width=10).grid(row=4, column=3, sticky="w", padx=4)
    Label(win, text="합계").grid(row=5, column=2, sticky="e", padx=4, pady=4)
    Label(win, textvariable=total_var, relief="groove", width=12).grid(row=5, column=3, sticky="w", padx=4, pady=4)

    def update_total():
        try:
            tot = sum(q*up for (_,_,q,up) in selected_items) - int(discount.get() or 0)
        except:
            tot = sum(q*up for (_,_,q,up) in selected_items)
        total_var.set(str(max(tot,0)))

    def save_visit():
        if not cust_box.get():
            messagebox.showwarning("확인","고객을 선택하세요."); return
        if not selected_items:
            messagebox.showwarning("확인","서비스를 1개 이상 추가하세요."); return
        cid = int(cust_box.get().split("|")[0].strip())
        v_at = visited_at.get().strip() or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        note_txt = note.get().strip() or None
        mtd = method.get()
        try: dc = int(discount.get() or 0)
        except: dc = 0

        # 트랜잭션
        cur = conn.cursor()
        try:
            cur.execute("START TRANSACTION")
            cur.execute("INSERT INTO crm_visit(customer_id, visited_at, note) VALUES (%s,%s,%s)", (cid, v_at, note_txt))
            visit_id = cur.lastrowid

            total = 0
            for (sid, _nm, q, up) in selected_items:
                cur.execute("""INSERT INTO crm_visit_item(visit_id, service_id, qty, unit_price)
                               VALUES (%s,%s,%s,%s)""", (visit_id, sid, q, up))
                total += q*up

            amount = max(total - dc, 0)
            cur.execute("""INSERT INTO crm_payment(visit_id, amount, method, discount, paid_at)
                           VALUES (%s,%s,%s,%s,%s)""", (visit_id, amount, mtd, dc, v_at))

            conn.commit()
            messagebox.showinfo("완료","방문 등록 완료!")
            win.destroy()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("오류", str(e))
        finally:
            cur.close()

    Button(win, text="저장", command=save_visit).grid(row=6, column=0, columnspan=4, pady=8)

def visit_list(parent):
    win = Toplevel(parent); win.title("방문 목록")
    key = StringVar()
    top = Frame(win); top.pack(fill="x", pady=6)
    Entry(top, textvariable=key, width=30).pack(side="left", padx=4)
    Button(top, text="🔍", command=lambda: load(key.get())).pack(side="left")

    cols=("방문ID","고객","연락처","일시","금액","수단","할인","비고")
    tree = ttk.Treeview(win, columns=cols, show="headings", height=16)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=110, anchor="center")
    tree.column("비고", width=180, anchor="w")
    tree.pack(fill=BOTH, expand=True, padx=6, pady=6)

    def load(keyword=""):
        like = f"%{keyword}%"
        rows = q_all("""
          SELECT v.visit_id, c.name, c.phone, v.visited_at,
                 p.amount, p.method, p.discount, v.note
          FROM crm_visit v
          JOIN crm_customer c ON c.customer_id = v.customer_id
          LEFT JOIN crm_payment p ON p.visit_id = v.visit_id
          WHERE c.name LIKE %s OR c.phone LIKE %s OR COALESCE(v.note,'') LIKE %s
          ORDER BY v.visited_at DESC
        """, (like, like, like))
        tree.delete(*tree.get_children())
        for r in rows:
            tree.insert("", "end", values=(
                r["visit_id"], r["name"], r["phone"] or "", r["visited_at"],
                r["amount"] or 0, r["method"] or "", r["discount"] or 0, r["note"] or ""
            ))
    load()

# ===================== 통계기능 =====================
def open_stats_menu():
    win = Toplevel(root); win.title("통계기능")
    Button(win, text="월별 매출", width=20, command=show_monthly_sales).pack(pady=6)
    Button(win, text="서비스별 매출(월 선택)", width=20, command=show_service_sales).pack(pady=6)
    Button(win, text="최장 단골 TOP10", width=20, command=show_top_regulars).pack(pady=6)
    Button(win, text="커트 평균 재방문 주기", width=20, command=show_avg_cut_cycle).pack(pady=6)

def show_monthly_sales():
    win = Toplevel(root); win.title("월별 매출")
    tree = ttk.Treeview(win, columns=("월","매출"), show="headings", height=14)
    tree.heading("월", text="월"); tree.heading("매출", text="매출")
    tree.column("월", width=120, anchor="center"); tree.column("매출", width=140, anchor="e")
    tree.pack(fill=BOTH, expand=True, padx=6, pady=6)
    rows = q_all("""
      SELECT DATE_FORMAT(v.visited_at, '%Y-%m') AS ym, SUM(p.amount) AS total
      FROM crm_visit v
      JOIN crm_payment p ON p.visit_id = v.visit_id
      GROUP BY ym ORDER BY ym DESC
    """, dictcur=False)
    for ym,total in rows:
        tree.insert("", "end", values=(ym, total))

def show_service_sales():
    win = Toplevel(root); win.title("서비스별 매출 (월 선택)")
    ym = StringVar(value=datetime.now().strftime("%Y-%m"))
    top=Frame(win); top.pack(fill="x", pady=6)
    Label(top, text="월(YYYY-MM)").pack(side="left", padx=4)
    Entry(top, textvariable=ym, width=10).pack(side="left", padx=4)
    tree = ttk.Treeview(win, columns=("서비스","매출"), show="headings", height=14)
    tree.heading("서비스", text="서비스"); tree.heading("매출", text="매출")
    tree.column("서비스", width=180); tree.column("매출", width=140, anchor="e")
    tree.pack(fill=BOTH, expand=True, padx=6, pady=6)
    def load():
        rows = q_all("""
          SELECT s.service_name, SUM(vi.qty*vi.unit_price) AS sales
          FROM crm_visit_item vi
          JOIN crm_visit v ON v.visit_id = vi.visit_id
          JOIN crm_service s ON s.service_id = vi.service_id
          WHERE DATE_FORMAT(v.visited_at, '%%Y-%%m') = %s
          GROUP BY s.service_name
          ORDER BY sales DESC
        """, (ym.get(),), dictcur=False)
        tree.delete(*tree.get_children())
        for name, sales in rows:
            tree.insert("", "end", values=(name, sales))
    Button(top, text="조회", command=load).pack(side="left", padx=4)
    load()

def show_top_regulars():
    win = Toplevel(root); win.title("최장 단골 TOP10")
    tree = ttk.Treeview(win, columns=("ID","이름","첫방문","연수"), show="headings", height=14)
    for c in ("ID","이름","첫방문","연수"):
        tree.heading(c, text=c)
        tree.column(c, width=120, anchor="center")
    tree.pack(fill=BOTH, expand=True, padx=6, pady=6)
    rows = q_all("""
      SELECT customer_id, name, first_visit_date,
             TIMESTAMPDIFF(YEAR, first_visit_date, CURRENT_DATE()) AS years_with_us
      FROM crm_customer
      WHERE first_visit_date IS NOT NULL
      ORDER BY years_with_us DESC, first_visit_date
      LIMIT 10
    """, dictcur=False)
    for cid, name, firstv, years in rows:
        tree.insert("", "end", values=(cid, name, firstv or "", years or 0))

def show_avg_cut_cycle():
    win = Toplevel(root); win.title("커트 평균 재방문 주기")
    lbl = Label(win, text="계산중..."); lbl.pack(padx=12, pady=12)
    row = q_all("""
      WITH cut_visits AS (
        SELECT v.customer_id, v.visited_at
        FROM crm_visit v
        JOIN crm_visit_item vi ON vi.visit_id = v.visit_id
        JOIN crm_service s ON s.service_id = vi.service_id
        WHERE s.service_name LIKE '커트%'
      ),
      diffs AS (
        SELECT customer_id,
               DATEDIFF(visited_at,
                        LAG(visited_at) OVER (PARTITION BY customer_id ORDER BY visited_at)) AS gap_days
        FROM cut_visits
      )
      SELECT ROUND(AVG(gap_days),1) AS avg_cut_cycle_days
      FROM diffs WHERE gap_days IS NOT NULL
    """)
    avgv = row[0]["avg_cut_cycle_days"] if row and row[0]["avg_cut_cycle_days"] is not None else "데이터 부족"
    lbl.config(text=f"커트 평균 재방문 주기: {avgv} 일")

# ===================== 기타기능 =====================
def open_other_menu():
    win = Toplevel(root); win.title("기타기능")
    Button(win, text="고객 CSV 내보내기", width=20, command=export_customers_csv).pack(pady=10)
    Button(win, text="서비스 마스터 보기", width=20, command=show_services).pack(pady=10)

def export_customers_csv():
    path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")], title="저장 위치 선택")
    if not path: return
    rows = q_all("""SELECT customer_id,name,phone,birthdate,gender,memo,first_visit_date,last_visit_date,is_regular
                    FROM crm_customer ORDER BY name""", dictcur=False)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["customer_id","name","phone","birthdate","gender","memo","first_visit_date","last_visit_date","is_regular"])
        for r in rows: w.writerow(r)
    messagebox.showinfo("완료","CSV로 내보냈습니다.")

def show_services():
    win = Toplevel(root); win.title("서비스 마스터")
    cols=("ID","서비스","기본가","활성")
    tree = ttk.Treeview(win, columns=cols, show="headings", height=14)
    for c in cols:
        tree.heading(c, text=c); tree.column(c, width=120, anchor="center")
        tree.heading(c, text=c); tree.column(c, width=120, anchor="center")
    tree.pack(fill=BOTH, expand=True, padx=6, pady=6)
    for r in get_services(active_only=False):
        tree.insert("", "end", values=(r["service_id"], r["service_name"], r["base_price"], "Y" if r.get("is_active",1) else "N"))

# ===================== 메인 윈도우 =====================
root = Tk()
root.title("고객 CRM 프로그램")
win_size = 520
root.geometry(f"{win_size}x{win_size}")
for i in range(2):
    root.grid_rowconfigure(i, weight=1, uniform="row")
    root.grid_columnconfigure(i, weight=1, uniform="col")

# (선택) 아이콘 PNG 경로 지정 — 없으면 이모지로 자동 대체됩니다.
icon_customer = load_icon_or_none("icons/고객.png")
icon_visit    = load_icon_or_none("icons/방문.png")
icon_stats    = load_icon_or_none("icons/통계.png")
icon_other    = load_icon_or_none("icons/기타.png")
root._icon_refs = (icon_customer, icon_visit, icon_stats, icon_other)  # GC 방지

def make_btn(text, img, cmd):
    if img:
        return Button(root, text=text, image=img, compound="top", command=cmd)
    else:
        # 아이콘 없으면 이모지 버튼
        emoji = {"고객관리":"👤","방문기록":"📅","통계기능":"📊","기타기능":"⚙️"}.get(text,"")
        return Button(root, text=f"{emoji}\n{text}", command=cmd, width=12, height=6)

btn1 = make_btn("고객관리", icon_customer, open_customer_menu)
btn2 = make_btn("방문기록", icon_visit, open_visit_menu)
btn3 = make_btn("통계기능", icon_stats, open_stats_menu)
btn4 = make_btn("기타기능", icon_other, open_other_menu)

btn1.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
btn2.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
btn3.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
btn4.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)

# 실행 직후 고객 목록 자동 오픈(원하면 주석)
root.after(150, lambda: open_customer_list(root, mode="view"))

root.mainloop()

import mysql.connector as mc

def get_conn():
    conn = mc.connect(
        host="localhost",
        user="root",
        password="0717",
        database="toy_proj",
        autocommit=True
    )
    cur = conn.cursor(dictionary=True)
    cur.execute("SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;")
    return conn, cur

conn, cur = get_conn()
cur.execute("SELECT NOW() as now")
print(cur.fetchone())
cur.close()
conn.close()






from tkinter import *
from tkinter import font
#
# root = Tk()
# root.title("고객 CRM 프로그램")
# root.geometry("500x500")
#
# # 버튼 글씨 크기 설정
# btn_font = ("맑은 고딕", 16, "bold")  # (글꼴, 크기, 스타일)
#
# for i in range(2):
#     root.grid_rowconfigure(i, weight=1, uniform="row")
#     root.grid_columnconfigure(i, weight=1, uniform="col")
#
# btn1 = Button(root, text="👤\n고객관리", font=btn_font, width=12, height=6)
# btn2 = Button(root, text="📅\n방문기록", font=btn_font, width=12, height=6)
# btn3 = Button(root, text="📊\n통계기능", font=btn_font, width=12, height=6)
# btn4 = Button(root, text="⚙️\n기타기능", font=btn_font, width=12, height=6)
#
# btn1.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
# btn2.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
# btn3.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
# btn4.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
#
# root.mainloop()
#
#
#
