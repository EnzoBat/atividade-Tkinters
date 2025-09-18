import tkinter as tk
from tkinter import ttk, messagebox
from app.models.paciente import Paciente
from app.repositories.paciente_repository import PacienteRepository
from app.repositories.consulta_repository import ConsultaRepository

class TelaPacientes(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.repo = PacienteRepository()
        self.consulta_repo = ConsultaRepository()
        self.sel_id = None
        self._build()
        self._load()

    def _build(self):
        self.pack(fill='both', expand=True)
        ttk.Label(self, text='Pacientes', font=('Arial', 16, 'bold')).pack(pady=6)

        form = ttk.Frame(self)
        form.pack(fill='x', padx=8, pady=4)

        ttk.Label(form, text='Nome:').grid(row=0, column=0, sticky='e')
        self.ent_nome = ttk.Entry(form, width=40)
        self.ent_nome.grid(row=0, column=1, sticky='we', padx=4, pady=2)

        ttk.Label(form, text='CPF:').grid(row=1, column=0, sticky='e')
        self.ent_cpf = ttk.Entry(form, width=20)
        self.ent_cpf.grid(row=1, column=1, sticky='we', padx=4, pady=2)

        ttk.Label(form, text='Nascimento (AAAA-MM-DD):').grid(row=2, column=0, sticky='e')
        self.ent_nasc = ttk.Entry(form, width=20)
        self.ent_nasc.grid(row=2, column=1, sticky='we', padx=4, pady=2)

        ttk.Label(form, text='Telefone:').grid(row=3, column=0, sticky='e')
        self.ent_tel = ttk.Entry(form, width=20)
        self.ent_tel.grid(row=3, column=1, sticky='we', padx=4, pady=2)

        btns = ttk.Frame(self)
        btns.pack(pady=4)
        ttk.Button(btns, text='Novo', command=self._novo).grid(row=0, column=0, padx=4)
        ttk.Button(btns, text='Salvar', command=self._salvar).grid(row=0, column=1, padx=4)
        ttk.Button(btns, text='Excluir', command=self._excluir).grid(row=0, column=2, padx=4)
        ttk.Button(btns, text='Buscar', command=self._buscar).grid(row=0, column=3, padx=4)
        ttk.Button(btns, text='Limpar', command=self._limpar).grid(row=0, column=4, padx=4)

        self.tree = ttk.Treeview(
            self,
            columns=('id', 'nome', 'cpf', 'nasc', 'tel'),
            show='headings',
            height=10
        )
        for col, text, width in (
            ('id', 'ID', 40),
            ('nome', 'Nome', 200),
            ('cpf', 'CPF', 120),
            ('nasc', 'Nascimento', 120),
            ('tel', 'Telefone', 120)
        ):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor='w')

        self.tree.pack(fill='both', expand=True, padx=8, pady=6)
        self.tree.bind('<<TreeviewSelect>>', self._on_select)

    def _load(self, items=None):
        for i in self.tree.get_children():
            self.tree.delete(i)

        items = items or self.repo.find()
        for p in items:
            self.tree.insert('', 'end', values=(
                p.id, p.nome, p.cpf,
                p.data_nascimento or '',
                p.telefone or ''
            ))

    def _on_select(self, _):
        selection = self.tree.selection()
        if not selection:
            return

        self.sel_id = int(self.tree.item(selection[0], 'values')[0])
        p = self.repo.get_by_id(self.sel_id)

        if p:
            for ent, val in (
                (self.ent_nome, p.nome),
                (self.ent_cpf, p.cpf),
                (self.ent_nasc, p.data_nascimento or ''),
                (self.ent_tel, p.telefone or '')
            ):
                ent.delete(0, tk.END)
                ent.insert(0, val)

    def _salvar(self):
        nome = self.ent_nome.get().strip()
        cpf = self.ent_cpf.get().strip()

        if not nome or not cpf:
            messagebox.showwarning('Aviso', 'Nome e CPF são obrigatórios.')
            return

        p = Paciente(
            id=self.sel_id,
            nome=nome,
            cpf=cpf,
            data_nascimento=self.ent_nasc.get().strip() or None,
            telefone=self.ent_tel.get().strip() or None
        )

        try:
            if p.id is None:
                self.sel_id = self.repo.create(p)
            else:
                self.repo.update(p)
            self._load()
        except Exception as e:
            messagebox.showerror('Erro', str(e))

    def _novo(self):
        self.sel_id = None
        self._limpar()

    def _limpar(self):
        for ent in (self.ent_nome, self.ent_cpf, self.ent_nasc, self.ent_tel):
            ent.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def _excluir(self):
        if self.sel_id is None:
            return

        if self.consulta_repo.has_future_for_paciente(self.sel_id):
            messagebox.showwarning('Aviso', 'Paciente possui consultas futuras.')
            return

        if messagebox.askyesno('Confirmar', 'Deseja excluir este paciente?'):
            try:
                self.repo.delete(self.sel_id)
                self.sel_id = None
                self._limpar()
                self._load()
            except Exception as e:
                messagebox.showerror('Erro', str(e))

    def _buscar(self):
        nome = self.ent_nome.get().strip() or None
        cpf = self.ent_cpf.get().strip() or None

        items = self.repo.find(nome=nome, cpf=cpf)

        if not items:
            messagebox.showinfo('Info', 'Nenhum paciente encontrado.')

        self._load(items)
