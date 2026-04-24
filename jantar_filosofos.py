import threading
import time
import random

NUM_FILOSOFOS   = 5
TEMPO_MIN       = 0.5
TEMPO_MAX       = 2.0
CICLOS_POR_FILO = 3

print_lock = threading.Lock()

def log(mensagem: str) -> None:
    with print_lock:
        print(mensagem)


class Filosofo(threading.Thread):
    def __init__(self, id_filosofo: int, garfos: list[threading.Lock]) -> None:
        super().__init__(daemon=True)
        self.id       = id_filosofo
        self.nome     = f"Filósofo {id_filosofo}"
        self.garfos   = garfos

        esquerdo  = id_filosofo
        direito   = (id_filosofo + 1) % NUM_FILOSOFOS

        self.garfo_primeiro  = min(esquerdo, direito)
        self.garfo_segundo   = max(esquerdo, direito)

    def pensar(self) -> None:
        duracao = random.uniform(TEMPO_MIN, TEMPO_MAX)
        log(f"[PENSANDO ] {self.nome} está pensando por {duracao:.1f}s...")
        time.sleep(duracao)

    def pegar_garfos(self) -> None:
        log(f"[TENTANDO  ] {self.nome} quer pegar os garfos "
            f"{self.garfo_primeiro} e {self.garfo_segundo}.")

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

    def run(self) -> None:
        for ciclo in range(1, CICLOS_POR_FILO + 1):
            log(f"\n{'─'*55}\n[CICLO {ciclo}/{CICLOS_POR_FILO}] {self.nome} inicia novo ciclo.")
            self.pensar()
            self.pegar_garfos()
            self.comer()
            self.devolver_garfos()

        log(f"[TERMINOU  ] {self.nome} concluiu todos os ciclos.")


def main() -> None:
    print("=" * 55)
    print("   JANTAR DOS FILÓSOFOS — Hierarquia de Recursos")
    print(f"   {NUM_FILOSOFOS} filósofos | {NUM_FILOSOFOS} garfos | {CICLOS_POR_FILO} ciclos cada")
    print("=" * 55)

    garfos = [threading.Lock() for _ in range(NUM_FILOSOFOS)]

    filosofos = [Filosofo(i, garfos) for i in range(NUM_FILOSOFOS)]
    for f in filosofos:
        f.start()

    for f in filosofos:
        f.join()

    print("\n" + "=" * 55)
    print("   Simulação concluída. Nenhum deadlock ocorreu.")
    print("=" * 55)


if __name__ == "__main__":
    main()

