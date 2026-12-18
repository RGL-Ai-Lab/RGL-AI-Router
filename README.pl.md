![RGL AI Router](docs/banner.svg)

# RGL AI Router
[English](README.md) · [Licencja MIT](LICENSE)

Biblioteka planowania tras modeli z rankingiem dowodowym, cooldownem i ograniczeniem kosztów.

![Schemat działania](docs/flow.svg)

Python 3.9+, bez dodatkowych bibliotek.

    git clone https://github.com/RGL-Ai-Lab/RGL-AI-Router.git
    cd RGL-AI-Router
    python3 router.py examples/routes.json --now 100

Przykład syntetyczny, z ustalonym czasem dla powtarzalności. Dla rzeczywistych danych pomiń --now. Schemat danych w examples i testach.

## Ograniczenia

Warstwa polityki, nie proxy LLM. Nie wywołuje dostawców ani nie przechowuje kluczy. Koszty w całkowitych mikrojednostkach jednej waluty podaje użytkownik. Plan nie zastępuje transakcyjnej rezerwacji budżetu; wykonawca odpowiada za współbieżność i brak ponowienia niepewnych wywołań.

    python3 -m unittest -v

Wersja 0.1.0 — samodzielny moduł, nie prywatna infrastruktura RGL.
