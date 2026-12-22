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
6. [Plan realizacji](#plan-realizacji)
7. [Planowane testy](#planowane-testy)
8. [Planowane rozszerzenia](#planowane-rozszerzenia)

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

## Plan realizacji

- [x] Wykonanie ćwiczeń startowych.
- [x] Wybór tematu projektu.
- [x] Utworzenie repozytorium GitHub.
- [ ] Opracowanie architektury projektu.
- [ ] Przygotowanie aplikacji internetowej.
- [ ] Przygotowanie obrazów Docker.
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
