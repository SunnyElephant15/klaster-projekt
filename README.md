# Mini-klaster Kubernetes

Projekt semestralny z przedmiotu „Wprowadzenie do przetwarzania w chmurze”.

- Temat 3 – Mini-klaster Kubernetes
- Autorzy – Rafał, Kacper, Daniel
- Grupa – 1
- Semestr zimowy 2026/2027

## Spis treści

1. [Ćwiczenia startowe](https://colab.research.google.com/github/SunnyElephant15/klaster-projekt/blob/main/Rafal_Projekt_Tematy_prac_semestralnych.ipynb)
2. [Cel projektu](#cel-projektu)
3. [Skład zespołu i podział pracy](#skład-zespołu-i-podział-pracy)
4. [Wykorzystane technologie](#wykorzystane-technologie)
5. [Architektura projektu](#architektura-projektu)
6. [Część aplikacyjna i budowa obrazów](#część-aplikacyjna-i-budowa-obrazów)
7. [Testy lokalne aplikacji (przed Kubernetes)](#testy-lokalne-aplikacji-przed-kubernetes)
8. [Integracja z Kubernetes i przekazanie do testów](#integracja-z-kubernetes-i-przekazanie-do-testów)
9. [Plan realizacji](#plan-realizacji)
10. [Planowane testy](#planowane-testy)
11. [Planowane rozszerzenia](#planowane-rozszerzenia)
12. [Odpowiedniki u dostawców chmurowych i kosztorys](#odpowiedniki-u-dostawców-chmurowych-i-kosztorys)

## Cel projektu

Celem projektu jest utworzenie klastra Kubernetes w środowisku
GitHub Codespaces z wykorzystaniem narzędzia kind oraz wdrożenie
aplikacji internetowej składającej się z dwóch współpracujących usług.

Aplikacja będzie realizowała funkcję licznika odwiedzin strony
internetowej. Informacje o liczbie odwiedzin będą przechowywane
we współdzielonej bazie danych Redis.

W ramach projektu zostaną przedstawione mechanizmy skalowania
aplikacji, automatycznego odtwarzania uszkodzonych podów,
aktualizacji kroczącej oraz przywracania poprzedniej wersji aplikacji.

Dodatkowym celem jest automatyzacja procesu tworzenia i usuwania
środowiska oraz oszacowanie kosztów jego utrzymania w chmurze
publicznej.

## Skład zespołu i podział pracy

| Osoba | Zakres prac |
|---|---|
| Rafał | Konfiguracja klastra Kubernetes, manifesty YAML, konfiguracja usług, automatyzacja wdrożenia i usuwania środowiska |
| Kacper | Przygotowanie aplikacji internetowej, integracja z Redis, budowa obrazów Docker oraz przygotowanie kolejnych wersji aplikacji |
| Daniel | Przeprowadzenie testów, dokumentacja wyników, porównanie usług chmurowych i przygotowanie kosztorysu |

## Wykorzystane technologie

| Technologia | Zastosowanie |
|---|---|
| GitHub | Repozytorium projektu i kontrola wersji |
| GitHub Codespaces | Środowisko pracy |
| Docker | Konteneryzacja aplikacji |
| Kubernetes | Zarządzanie kontenerami |
| kind | Utworzenie lokalnego klastra Kubernetes |
| kubectl | Zarządzanie zasobami klastra |
| Python Flask | Aplikacja internetowa |
| Redis | Przechowywanie liczby odwiedzin |
| YAML | Definiowanie zasobów Kubernetes |
| Bash / Makefile | Automatyzacja wdrożenia |

## Architektura projektu

Projekt zakłada utworzenie jednowęzłowego klastra Kubernetes
w środowisku GitHub Codespaces.

W klastrze zostaną uruchomione dwa wdrożenia (Deployment):

- WEB – aplikacja internetowa działająca początkowo w dwóch replikach,
- Redis – baza danych działająca w jednej replice.

Komunikacja pomiędzy aplikacją a bazą danych będzie realizowana
za pomocą obiektów Service.

Konfiguracja aplikacji zostanie przekazana za pomocą ConfigMap.
Dla poszczególnych kontenerów zostaną określone wymagania
i limity wykorzystania procesora oraz pamięci operacyjnej.

### Schemat architektury

```mermaid
flowchart TD
    U["Użytkownik"]

    subgraph CS["GitHub Codespaces"]
        PF["Port Forwarding 8080"]

        subgraph K8S["Klaster Kubernetes - kind"]
            SW["Service WEB"]

            subgraph WEB["Deployment WEB"]
                W1["Pod WEB 1"]
                W2["Pod WEB 2"]
            end

            CM["ConfigMap"]
            SR["Service Redis"]

            subgraph REDIS["Deployment Redis"]
                DB[("Redis")]
            end

            SW --> W1
            SW --> W2
            CM -.-> W1
            CM -.-> W2
            W1 --> SR
            W2 --> SR
            SR --> DB
        end

        PF --> SW
    end

    U --> PF
```

### Zasada działania

1. Użytkownik otwiera stronę internetową.
2. Żądanie trafia do jednej z replik aplikacji WEB.
3. Aplikacja nawiązuje połączenie z Redis.
4. Wartość licznika odwiedzin zostaje zwiększona.
5. Użytkownik otrzymuje stronę zawierającą aktualną liczbę
   odwiedzin, nazwę poda oraz wersję aplikacji.

Wszystkie repliki aplikacji korzystają ze wspólnej bazy danych,
dzięki czemu licznik jest niezależny od liczby działających
replik aplikacji WEB.

## Część aplikacyjna i budowa obrazów

Aplikacja znajduje się w katalogu `app/` (`app.py`, `templates/index.html`,
`static/style.css`, `requirements.txt`, `Dockerfile`, `.dockerignore`).
Uruchamia Flask + Gunicorn na `0.0.0.0:8000` jako użytkownik nie-root
(`appuser`, `uid=1000`), a konfigurację pobiera ze zmiennych środowiskowych
(`APP_TITLE`, `REDIS_HOST`, `REDIS_PORT`, `APP_VERSION`, `HOSTNAME`).

- `GET /` – wykonuje jeden atomowy `INCR page_views` w Redis i zwraca widok z tytułem, licznikiem, nazwą poda oraz wersją.
- `GET /api/stats` – zwraca JSON (`visits`, `pod`, `version`) bez zmiany licznika (gdy klucz nie istnieje, przyjmuje `0`).
- `GET /healthz` – sprawdza wyłącznie proces WWW (`200`).
- `GET /readyz` – sprawdza `PING` do Redis z krótkim limitem czasu; przy braku bazy zwraca `503`. Sondy nie zmieniają licznika.

Budowa obu wersji z **tego samego stanu repozytorium** (w `app/templates/index.html` i `app/static/style.css` dodano wyróżnienie wizualne wersji `1.1` na potrzeby `RollingUpdate`):

```bash
docker build --no-cache -t cloudcounter-web:1.0 --build-arg APP_VERSION=1.0 ./app
docker build --no-cache -t cloudcounter-web:1.1 --build-arg APP_VERSION=1.1 ./app
```

## Testy lokalne aplikacji (przed Kubernetes)

Weryfikacja wykonana w odizolowanej sieci Dockera (`cloudcounter-net`) z aliasem `redis` (bez wystawiania bazy na zewnątrz):

```bash
docker network create cloudcounter-net

docker run -d --name redis-local \
  --network cloudcounter-net \
  --network-alias redis \
  redis:7-alpine redis-server --appendonly yes

docker run -d --name web-local \
  --network cloudcounter-net \
  -p 8000:8000 \
  -e APP_TITLE=CloudCounter \
  -e REDIS_HOST=redis \
  -e REDIS_PORT=6379 \
  -e HOSTNAME=local-web-1 \
  cloudcounter-web:1.0

docker exec web-local id
curl -s http://127.0.0.1:8000/api/stats
curl -s -o /dev/null -w "GET / -> %{http_code}\n" http://127.0.0.1:8000/
curl -s -o /dev/null -w "GET / -> %{http_code}\n" http://127.0.0.1:8000/
curl -s http://127.0.0.1:8000/api/stats
curl -s -o /dev/null -w "healthz=%{http_code}\n" http://127.0.0.1:8000/healthz
curl -s -o /dev/null -w "readyz=%{http_code}\n" http://127.0.0.1:8000/readyz

docker stop redis-local
curl -s -o /dev/null -w "down healthz=%{http_code}\n" http://127.0.0.1:8000/healthz
curl -s -o /dev/null -w "down readyz=%{http_code}\n" http://127.0.0.1:8000/readyz
curl -s -o /dev/null -w "down stats=%{http_code}\n" http://127.0.0.1:8000/api/stats

docker start redis-local
docker rm -f web-local
docker run -d --name web-local \
  --network cloudcounter-net \
  -p 8000:8000 \
  -e APP_TITLE=CloudCounter \
  -e REDIS_HOST=redis \
  -e REDIS_PORT=6379 \
  -e HOSTNAME=local-web-2 \
  cloudcounter-web:1.1

sleep 1
curl -s http://127.0.0.1:8000/api/stats

docker rm -f web-local redis-local
docker network rm cloudcounter-net
```

Potwierdzone rezultaty lokalne: `uid=1000(appuser)`, licznik `0` -> `2` (bez inkrementacji na `/api/stats`), przy zatrzymanym Redis `/healthz` = `200`, `/readyz` = `503`, `/api/stats` = `503`, a po podmianie na `1.1` licznik `2` pozostał zachowany.

## Integracja z Kubernetes i przekazanie do testów

- **Uzgodnienia do `k8s/30-web.yaml`:** nazwa kontenera `web`, `Deployment` (2 repliki, `maxSurge: 1`, `maxUnavailable: 0`, `requests`/`limits`, zmienne z `ConfigMap` `web-config` w namespace `cloudcounter`), `Service` `web` (`port: 80`, `targetPort: 8000`).
- **Import obrazów do klastra `kind` (w środowisku z zainstalowanym `kind`):**
  ```bash
  kind load docker-image cloudcounter-web:1.0 cloudcounter-web:1.1 --name cloudcounter
  ```
- **Uwaga środowiskowa:** w Codespace używanym do budowy aplikacji narzędzie `kind` nie było zainstalowane, więc import do klastra oraz testy klastrowe (skalowanie `2 -> 5 -> 2`, wspólny licznik z różnych podów, samonaprawa, `RollingUpdate` `1.0 -> 1.1`, `rollback` do `1.0`) należy wykonać w środowisku z `kind` i odnotować jako osobne wyniki (nie mieszając ich z wcześniejszymi pomiarami infrastruktury Rafała).

## Plan realizacji

- [x] Wykonanie ćwiczeń startowych.
- [x] Wybór tematu projektu.
- [x] Utworzenie repozytorium GitHub.
- [x] Opracowanie architektury projektu.
- [x] Przygotowanie aplikacji internetowej.
- [x] Przygotowanie obrazów Docker.
- [ ] Utworzenie klastra Kubernetes.
- [ ] Przygotowanie manifestów YAML.
- [ ] Konfiguracja Deployment oraz Service.
- [ ] Konfiguracja ConfigMap.
- [ ] Konfiguracja limitów zasobów.
- [ ] Automatyzacja tworzenia i usuwania środowiska.
- [ ] Przeprowadzenie testów.
- [ ] Wdrożenie dodatkowych rozszerzeń.
- [ ] Przygotowanie kosztorysu.
- [ ] Przygotowanie dokumentacji końcowej.
- [ ] Przygotowanie prezentacji.

## Planowane testy

| Test | Sposób realizacji | Oczekiwany rezultat |
|---|---|---|
| Skalowanie | Zwiększenie liczby replik z 2 do 5 | Uruchomienie dodatkowych podów |
| Skalowanie w dół | Zmniejszenie liczby replik z 5 do 2 | Usunięcie nadmiarowych podów |
| Samonaprawa | Ręczne usunięcie jednego poda WEB | Automatyczne utworzenie nowego poda |
| Rolling Update | Aktualizacja aplikacji z wersji 1.0 do 1.1 | Stopniowa wymiana podów przy zachowaniu dostępności |
| Rollback | Przywrócenie wersji 1.0 | Powrót do poprzedniej wersji aplikacji |
| Współdzielenie danych | Obsługa żądań przez różne repliki WEB | Zachowanie wspólnego licznika odwiedzin |

## Planowane rozszerzenia

W ramach rozszerzenia projektu planowane jest wdrożenie:

- sond żywotności (Liveness Probe),
- sond gotowości (Readiness Probe),
- trwałego woluminu danych dla Redis (PersistentVolumeClaim),
- automatyzacji testów działania aplikacji,
- pomiaru dostępności aplikacji podczas aktualizacji.

## Odpowiedniki u dostawców chmurowych i kosztorys

W ramach projektu zostaną porównane rozwiązania oferowane przez:

- Amazon Web Services – Elastic Kubernetes Service (EKS),
- Microsoft Azure – Azure Kubernetes Service (AKS),
- Google Cloud – Google Kubernetes Engine (GKE).

Na podstawie oficjalnego kalkulatora cen jednego z dostawców
zostanie przygotowany miesięczny kosztorys utrzymania klastra
zarządzanego składającego się z dwóch węzłów.