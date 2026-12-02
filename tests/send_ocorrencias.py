import math
import random
import uuid
import httpx

API_URL = "http://127.0.0.1:8000/ocorrencias"
TOTAL_OCORRENCIAS = 300

DEFAULT_PHOTO_URL = (
    "https://zwwnqppthazgaibvvrdn.supabase.co/storage/v1/object/public/"
    "UrbInclusiva/ff5d5e77-49b6-4832-829f-cb4acde7f805.webp"
)

FOTOS_POR_CATEGORIA = {
    "degrau_elevado": (
        "https://zwwnqppthazgaibvvrdn.supabase.co/storage/v1/object/public/"
        "UrbInclusiva/22d5b15b-c174-42d5-a518-51af264e8b37.jpg"
    ),
    "obra_sem_rota": (
        "https://zwwnqppthazgaibvvrdn.supabase.co/storage/v1/object/public/"
        "UrbInclusiva/40e8d259-3447-4f1c-89d7-0810054b6740.jpg"
    ),
    "boca_de_lobo": (
        "https://zwwnqppthazgaibvvrdn.supabase.co/storage/v1/object/public/"
        "UrbInclusiva/2b833905-a0ed-4884-98a7-7a735c480b8d.jpg"
    ),
    "piso_tatil": (
        "https://zwwnqppthazgaibvvrdn.supabase.co/storage/v1/object/public/"
        "UrbInclusiva/2109c8ee-dda3-4ae8-b91f-78aba5af7f4d.jpg"
    ),
    "calcada_quebrada": (
        "https://zwwnqppthazgaibvvrdn.supabase.co/storage/v1/object/public/"
        "UrbInclusiva/633f1941-fe7b-4ba1-ab76-fd5946e8ff6e.jpg"
    ),
}

CATEGORIAS = [
    "calcada_quebrada",
    "piso_tatil",
    "rampa_ausente",
    "rampa_inadequada",
    "degrau_elevado",
    "obstaculo_fixo",
    "bloqueio_temporario",
    "semaforo_sonoro",
    "boca_de_lobo",
    "obra_sem_rota",
    "outra_barreira",
]

# Regiões distribuídas por toda a malha urbana de Cuiabá - MT (Norte, Sul, Leste, Oeste e Centro)
CENTROS_CUIABA = {
    "Centro Histórico": (-15.5989, -56.0949),
    "Porto / Orla": (-15.6125, -56.1025),
    "Goiabeiras / Duque de Caxias": (-15.5880, -56.1080),
    "Santa Rosa": (-15.5760, -56.1150),
    "Ribeirão do Lipa": (-15.5630, -56.1080),
    "Quilombo / Bosque da Saúde": (-15.5780, -56.0850),
    "Yumit Hub / Av. do CPA": (-15.5823, -56.0772),
    "Centro Político Administrativo": (-15.5655, -56.0730),
    "CPA I - IV / Morada da Serra": (-15.5530, -56.0580),
    "Alvorada / Rodoviária": (-15.5740, -56.0960),
    "Araés / Lixeira": (-15.5920, -56.0860),
    "Jardim das Américas / Europa": (-15.6050, -56.0750),
    "UFMT / Boa Esperança": (-15.6083, -56.0632),
    "Dom Aquino / Praeiro": (-15.6150, -56.0880),
    "Coxipó / Fernando Corrêa": (-15.6220, -56.0480),
    "Jardim Imperial": (-15.6120, -56.0350),
    "Tijucal / Osmar Cabral": (-15.6360, -56.0280),
    "Parque Cuiabá": (-15.6420, -56.0550),
    "Pedra 90": (-15.6450, -55.9850),
}


def gerar_coordenada_proxima(
    lat_centro: float, lng_centro: float, raio_metros: float = 1100.0
) -> tuple[float, float]:
    """Gera uma coordenada aleatória uniformemente distribuída dentro de um raio em metros."""
    raio_graus = raio_metros / 111320.0
    u = random.random()
    v = random.random()
    w = raio_graus * math.sqrt(u)
    t = 2 * math.pi * v

    delta_lat = w * math.cos(t)
    delta_lng = (w * math.sin(t)) / math.cos(math.radians(lat_centro))

    return round(lat_centro + delta_lat, 6), round(lng_centro + delta_lng, 6)


def popular_ocorrencias():
    regioes = list(CENTROS_CUIABA.items())
    tarefas = [regioes[i % len(regioes)] for i in range(TOTAL_OCORRENCIAS)]
    random.shuffle(tarefas)

    sucessos = 0
    erros = 0
    device_id_atual = str(uuid.uuid4())

    with httpx.Client(timeout=15.0) as client:
        for i, (regiao, (lat_base, lng_base)) in enumerate(tarefas):
            # Troca o X-Device-Id a cada 3 requisições para não bater no rate limit (429)
            if i % 3 == 0:
                device_id_atual = str(uuid.uuid4())

            categoria = random.choice(CATEGORIAS)
            lat, lng = gerar_coordenada_proxima(lat_base, lng_base, raio_metros=1100.0)
            payload = {
                "category": categoria,
                "latitude": lat,
                "longitude": lng,
                "photo_url": FOTOS_POR_CATEGORIA.get(categoria, DEFAULT_PHOTO_URL),
            }
            headers = {"X-Device-Id": device_id_atual}

            try:
                resp = client.post(API_URL, json=payload, headers=headers)
                if resp.status_code == 201:
                    sucessos += 1
                    print(
                        f"[{i + 1:03d}/{TOTAL_OCORRENCIAS}] OK ({regiao}) -> "
                        f"{categoria} ({lat}, {lng})"
                    )
                else:
                    erros += 1
                    print(
                        f"[{i + 1:03d}/{TOTAL_OCORRENCIAS}] ERRO {resp.status_code}: {resp.text}"
                    )
            except httpx.RequestError as exc:
                erros += 1
                print(f"[{i + 1:03d}/{TOTAL_OCORRENCIAS}] FALHA DE CONEXÃO: {exc}")

    print(f"\nFinalizado! Criados: {sucessos} | Falhas: {erros}")


if __name__ == "__main__":
    popular_ocorrencias()