import pandas as pd
import sys
import json
import unicodedata

# ==========================================
# 1️⃣ VALIDAR ARGUMENTOS
# ==========================================
if len(sys.argv) < 3:
    print("Uso: python conciliar.py movimiento.xlsx banco.xlsx")
    sys.exit(1)

ruta_movimiento = sys.argv[1]
ruta_banco = sys.argv[2]

# ==========================================
# 2️⃣ FUNCIONES
# ==========================================
def limpiar_texto(texto):
    """Quitar espacios, mayúsculas y acentos"""
    texto = str(texto).strip().upper()
    texto = unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode('utf-8')
    return texto

def normalizar_columna(col):
    """Normalizar nombres de columnas"""
    return limpiar_texto(col)

# Función para chequear si es gasto bancario
def es_gasto_bancario(descripcion):
    desc = limpiar_texto(descripcion)
    for gasto in excluir_descripciones:
        if gasto in desc:
            return True
    return False

# ==========================================
# 3️⃣ CARGAR ARCHIVOS
# ==========================================
mov = pd.read_excel(ruta_movimiento, header=7)
ban = pd.read_excel(ruta_banco)

# Normalizar nombres de columnas
mov.columns = [normalizar_columna(c) for c in mov.columns]
ban.columns = [normalizar_columna(c) for c in ban.columns]

# ==========================================
# 4️⃣ EXCLUIR GASTOS BANCARIOS
# ==========================================
excluir_descripciones = [
    "ABONO INTERESES AHORROS",
    "SERVICIO PAGO A OTROS BANCOS",
    "COBRO IVA PAGOS AUTOMATICOS",
    "SERVICIO PAGO A PROVEEDORES",
    "SERVICIO PAGO DE NOMINA",
    "SERVICIO PAGOS A TERCEROS",
    "IMPTO GOBIERNO 4X1000",
    "SERVICIO E-MAILS ENVIADOS",
    "IVA COMISION E-MAILS",
    "CUOTA MANEJO TRJ DEB 01 26",
    "CUOTA PLAN CANAL NEGOCIOS",
    "IVA CUOTA PLAN CANAL NEGOCIOS"
]

# Asegurar columna DESCRIPCION
if "DESCRIPCION" not in mov.columns:
    mov["DESCRIPCION"] = ""
if "DESCRIPCION" not in ban.columns:
    ban["DESCRIPCION"] = ""

# Limpiar textos de las descripciones
mov["DESCRIPCION"] = mov["DESCRIPCION"].astype(str).apply(limpiar_texto)
ban["DESCRIPCION"] = ban["DESCRIPCION"].astype(str).apply(limpiar_texto)

# Filtrado robusto de gastos bancarios
mov = mov[~mov["DESCRIPCION"].apply(es_gasto_bancario)]
ban = ban[~ban["DESCRIPCION"].apply(es_gasto_bancario)]

# ==========================================
# 5️⃣ CONVERTIR A NUMÉRICO
# ==========================================
for col in ["DEBITO", "CREDITO"]:
    if col in mov.columns:
        mov[col] = pd.to_numeric(mov[col], errors="coerce")

if "CREDITO" in mov.columns:
    mov["CREDITO"] = mov["CREDITO"] * -1

if "VALOR" in ban.columns:
    ban["VALOR"] = pd.to_numeric(ban["VALOR"], errors="coerce")

# ==========================================
# 6️⃣ ELIMINAR CEROS
# ==========================================
filtros = []
for col in ["DEBITO", "CREDITO"]:
    if col in mov.columns:
        filtros.append(mov[col] != 0)

if filtros:
    condicion = filtros[0]
    for f in filtros[1:]:
        condicion = condicion | f
    mov = mov[condicion]

if "VALOR" in ban.columns:
    ban = ban[ban["VALOR"] != 0]

# ==========================================
# 7️⃣ CONFIGURAR TOLERANCIA
# ==========================================
TOLERANCIA = 3.0  # pesos de diferencia permitidos

# ==========================================
# 8️⃣ PREPARAR RESULTADOS
# ==========================================
coincidencias = []
solo_banco = []
solo_movimiento = []

banco_usado = set()
movimiento_usado = set()

# ==========================================
# 9️⃣ CICLO 1 — BANCO VS MOVIMIENTO CON TOLERANCIA
# ==========================================
for idx_banco, row_banco in ban.iterrows():
    valor_banco = row_banco.get("VALOR")
    if pd.isna(valor_banco):
        continue

    encontrado = False
    for idx_mov, row_mov in mov.iterrows():
        if idx_mov in movimiento_usado:
            continue

        for columna in ["DEBITO", "CREDITO"]:
            if columna not in mov.columns:
                continue

            valor_mov = row_mov[columna]

            if pd.notna(valor_mov) and abs(valor_mov - valor_banco) <= TOLERANCIA:
                coincidencias.append({
                    "valor_mov": float(valor_mov),
                    "valor_banco": float(valor_banco),
                    "fila_banco": int(idx_banco + 1),
                    "fila_movimiento": int(idx_mov + 1),
                    "tipo": columna,
                    "diferencia": round(valor_mov - valor_banco, 2)
                })
                banco_usado.add(idx_banco)
                movimiento_usado.add(idx_mov)
                encontrado = True
                break
        if encontrado:
            break

    if not encontrado:
        solo_banco.append({
            "valor": float(valor_banco),
            "fila_banco": int(idx_banco + 1)
        })

# ==========================================
# 🔟 CICLO 2 — SOLO MOVIMIENTO
# ==========================================
for idx_mov, row_mov in mov.iterrows():
    if idx_mov in movimiento_usado:
        continue

    for columna in ["DEBITO", "CREDITO"]:
        if columna not in mov.columns:
            continue

        valor_mov = row_mov[columna]
        if pd.notna(valor_mov):
            solo_movimiento.append({
                "valor": float(valor_mov),
                "fila_movimiento": int(idx_mov + 1),
                "tipo": columna
            })

# ==========================================
# 1️⃣1️⃣ RESULTADO FINAL CON TOTALES DE REGISTROS
# ==========================================
resultado = {
    "coinciden": coincidencias,
    "solo_banco": solo_banco,
    "solo_movimiento": solo_movimiento,
    "totales": {
        "coinciden": len(coincidencias),
        "solo_banco": len(solo_banco),
        "solo_movimiento": len(solo_movimiento)
    }
}

print(json.dumps(resultado, ensure_ascii=False, indent=2))