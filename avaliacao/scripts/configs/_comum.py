"""Funções reaproveitadas pelos configs. Cada config define as tabelas e
colunas do seu sistema e chama `instalar(globals())`."""
import datetime
import sqlite3

import tcc


def instalar(g):
    T_USER = g["T_USER"]
    T_LIVRO, T_EMP = g["T_LIVRO"], g["T_EMP"]
    C_TITULO = g.get("C_TITULO", "titulo")
    C_EMP_LIVRO = g.get("C_EMP_LIVRO", "livro_id")
    C_EMP_USER = g.get("C_EMP_USER", "usuario_id")
    C_PREVISTA = g["C_PREVISTA"]
    # quando o empréstimo aponta para um perfil e não para o usuário
    J_EMP_USER = g.get("J_EMP_USER", f"join {T_USER} u on u.id = e.{C_EMP_USER}")

    def usuarios(sid):
        cols = [r[1] for r in tcc.sql(sid, f"pragma table_info({T_USER})")]
        extra = [c for c in ("role", "perfil", "tipo", "tipo_usuario", "is_bibliotecario") if c in cols]
        sel = ", ".join(["username", "is_staff", "is_superuser"] + extra)
        base = tcc.sql(sid, f"select {sel} from {T_USER} order by id")
        if g.get("Q_PERFIS"):
            return base, tcc.sql(sid, g["Q_PERFIS"])
        return base

    def livros(sid):
        return tcc.sql(sid, f"select * from {T_LIVRO} order by id")

    def emprestimos(sid):
        return tcc.sql(sid, f"select e.*, l.{C_TITULO}, u.username from {T_EMP} e "
                            f"join {T_LIVRO} l on l.id = e.{C_EMP_LIVRO} {J_EMP_USER} order by e.id")

    def id_livro(sid, titulo):
        r = tcc.sql(sid, f"select id from {T_LIVRO} where {C_TITULO} = ?", (titulo,))
        return r[0][0] if r else 0

    def _emp(sid, titulo, user):
        return tcc.sql(sid, f"select e.id from {T_EMP} e join {T_LIVRO} l on l.id = e.{C_EMP_LIVRO} "
                            f"{J_EMP_USER} where l.{C_TITULO} = ? and u.username = ? order by e.id",
                       (titulo, user))

    def id_emprestimo(sid, titulo, user):
        r = _emp(sid, titulo, user)
        return r[-1][0] if r else 0

    def tem_emprestimo(sid, titulo, user):
        return bool(_emp(sid, titulo, user))

    def tem_emprestimo_passado(sid, data):
        return bool(tcc.sql(sid, f"select id from {T_EMP} where substr({C_PREVISTA},1,10) = ?", (data,)))

    def forca_data_passada(sid, titulo, user, data):
        eid = id_emprestimo(sid, titulo, user)
        atual = tcc.sql(sid, f"select {C_PREVISTA} from {T_EMP} where id = ?", (eid,))[0][0]
        novo = data + str(atual)[10:]  # preserva a parte de hora, se houver
        try:
            return tcc.sql(sid, f"update {T_EMP} set {C_PREVISTA} = ? where id = ?", (novo, eid))
        except sqlite3.IntegrityError as e:
            # restrição "prevista >= data do empréstimo": recua também a data do empréstimo
            c_emp = g["C_DATA_EMP"]
            emp_atual = tcc.sql(sid, f"select {c_emp} from {T_EMP} where id = ?", (eid,))[0][0]
            d = (datetime.date.fromisoformat(data) - datetime.timedelta(days=10)).isoformat()
            novo_emp = d + str(emp_atual)[10:]
            print(f"   {e}; recuando também {c_emp} para {novo_emp}")
            return tcc.sql(sid, f"update {T_EMP} set {C_PREVISTA} = ?, {c_emp} = ? where id = ?",
                           (novo, novo_emp, eid))

    for nome, fn in list(locals().items()):
        if callable(fn) and nome not in g:
            g[nome] = fn
