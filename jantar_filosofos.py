"""
Jantar dos Filósofos - Implementação em Python
Disciplina: Sistemas Operacionais
Solução: Hierarquia de Recursos (Resource Ordering)

Estratégia adotada para evitar deadlock:
    - Cada filósofo tenta pegar primeiro o garfo de menor índice.
    - Isso quebra a circularidade que causaria deadlock, pois nunca
      haverá um ciclo de espera completo entre todos os filósofos.
"""

import threading
import time
import random

# ─── Configurações ─────────────────────────────────────────────────────────────
NUM_FILOSOFOS   = 5
TEMPO_MIN       = 0.5   # segundos (mínimo para pensar/comer)
TEMPO_MAX       = 2.0   # segundos (máximo para pensar/comer)
CICLOS_POR_FILO = 3     # quantas vezes cada filósofo come antes de parar

# Lock global apenas para evitar mistura de linhas no terminal
print_lock = threading.Lock()

def log(mensagem: str) -> None:
    """Exibe uma mensagem no terminal de forma thread-safe."""
    with print_lock:
        print(mensagem)


# ─── Classe principal ───────────────────────────────────────────────────────────
class Filosofo(threading.Thread):
    """
    Representa um filósofo que alterna entre pensar e comer.

    Solução de deadlock: Hierarquia de Recursos
        - Garfos são numerados de 0 a N-1.
        - Cada filósofo sempre pega primeiro o garfo de MENOR índice.
        - Resultado: o filósofo 4 (que normalmente pegaria garfo 4 antes
          do garfo 0) passa a pegar garfo 0 primeiro — quebrando o ciclo.
    """

    def __init__(self, id_filosofo: int, garfos: list[threading.Lock]) -> None:
        super().__init__(daemon=True)
        self.id       = id_filosofo
        self.nome     = f"Filósofo {id_filosofo}"
        self.garfos   = garfos

        # Índices dos dois garfos que este filósofo usa
        esquerdo  = id_filosofo
        direito   = (id_filosofo + 1) % NUM_FILOSOFOS

        # ── Hierarquia de recursos: pega o menor índice primeiro ──────────────
        self.garfo_primeiro  = min(esquerdo, direito)
        self.garfo_segundo   = max(esquerdo, direito)

    # ── Ações ──────────────────────────────────────────────────────────────────

    def pensar(self) -> None:
        duracao = random.uniform(TEMPO_MIN, TEMPO_MAX)
        log(f"[PENSANDO ] {self.nome} está pensando por {duracao:.1f}s...")
        time.sleep(duracao)

    def pegar_garfos(self) -> None:
        log(f"[TENTANDO  ] {self.nome} quer pegar os garfos "
            f"{self.garfo_primeiro} e {self.garfo_segundo}.")

        # Adquire garfos na ordem hierárquica (menor índice primeiro)
        self.garfos[self.garfo_primeiro].acquire()
        log(f"[GARFO     ] {self.nome} pegou garfo {self.garfo_primeiro}.")

        self.garfos[self.garfo_segundo].acquire()
        log(f"[GARFO     ] {self.nome} pegou garfo {self.garfo_segundo}.")

    def comer(self) -> None:
        duracao = random.uniform(TEMPO_MIN, TEMPO_MAX)
        log(f"[COMENDO   ] {self.nome} está comendo por {duracao:.1f}s "
            f"(garfos {self.garfo_primeiro} e {self.garfo_segundo}).")
        time.sleep(duracao)

    def devolver_garfos(self) -> None:
        self.garfos[self.garfo_primeiro].release()
        self.garfos[self.garfo_segundo].release()
        log(f"[DEVOLVEU  ] {self.nome} devolveu os garfos "
            f"{self.garfo_primeiro} e {self.garfo_segundo}.")

    # ── Ciclo de vida ──────────────────────────────────────────────────────────

    def run(self) -> None:
        for ciclo in range(1, CICLOS_POR_FILO + 1):
            log(f"\n{'─'*55}\n[CICLO {ciclo}/{CICLOS_POR_FILO}] {self.nome} inicia novo ciclo.")
            self.pensar()
            self.pegar_garfos()
            self.comer()
            self.devolver_garfos()

        log(f"[TERMINOU  ] {self.nome} concluiu todos os ciclos.")


# ─── Ponto de entrada ───────────────────────────────────────────────────────────
def main() -> None:
    print("=" * 55)
    print("   JANTAR DOS FILÓSOFOS — Hierarquia de Recursos")
    print(f"   {NUM_FILOSOFOS} filósofos | {NUM_FILOSOFOS} garfos | {CICLOS_POR_FILO} ciclos cada")
    print("=" * 55)

    # Cria um Lock (mutex) por garfo
    garfos = [threading.Lock() for _ in range(NUM_FILOSOFOS)]

    # Instancia e inicia todos os filósofos
    filosofos = [Filosofo(i, garfos) for i in range(NUM_FILOSOFOS)]
    for f in filosofos:
        f.start()

    # Aguarda todos terminarem
    for f in filosofos:
        f.join()

    print("\n" + "=" * 55)
    print("   Simulação concluída. Nenhum deadlock ocorreu.")
    print("=" * 55)


if __name__ == "__main__":
    main()
