# Sonoff TX Ultimate — ESPHome EU

[![Validate ESPHome profiles](https://github.com/ozziemandias1987/sonoff-tx-ultimate-esphome/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/ozziemandias1987/sonoff-tx-ultimate-esphome/actions/workflows/validate.yml)

[English](README.md) · [Architektura](docs/architecture.md) · [ESP-NOW](docs/espnow.md) · [Walidacja](docs/validation.md)

Modułowe konfiguracje ESPHome dla europejskich przełączników Sonoff TX Ultimate w wersjach 1–4 gang. Ten sam mechanizm obsługuje dotyk, podświetlenie, przekaźniki lokalne, pola zdalne i fizyczne kopie stanu przekaźnika.

Projekt powstał w wyniku rozwoju działającej instalacji Home Assistant. Bazuje na komponencie UART autorstwa [SmartHome yourself](https://github.com/SmartHome-yourself/sonoff-tx-ultimate-for-esphome). Nie jest oficjalnym firmware SONOFF.

## Najważniejsze możliwości

- Wspólna konfiguracja sprzętowa, obsługi dotyku i LED dla 1–4 pól.
- Sterowanie lokalne niezależne od Home Assistant.
- Wibracje, krótka blokada kolejnego dotyku, podświetlenie stanu oraz tryb nocny automatyczny i ręczny.
- ESP-NOW v2: jawne komendy ON/OFF i synchronizacja z autorytatywnym stanem przekaźnika.
- Możliwość sterowania jednym przekaźnikiem z wielu paneli, niezależnie od liczby pól w urządzeniach.
- Tryb Remote bez sterowania własnym GPIO oraz Mirror, w którym lokalny przekaźnik podąża za potwierdzonym stanem urządzenia właściciela.
- Diagnostyka dostępności per pole i blokowanie komend przy nieaktualnym stanie.

## Profile

| Plik | Sprzęt | Funkcja |
|---|---|---|
| `txu-1gang.yaml` | EU 1-gang | L1 lokalne |
| `txu-2gang.yaml` | EU 2-gang | L1–L2 lokalne |
| `txu-3gang.yaml` | EU 3-gang | L1–L3 lokalne |
| `txu-4gang.yaml` | EU 4-gang | L1–L4 lokalne |
| `txu-espnow-owner.yaml` | EU 2-gang | Właściciel L1/L2 dla jednego panelu |
| `txu-espnow-remote.yaml` | EU 3-gang | L1 lokalne, L2/L3 zdalne |
| `txu-espnow-owner-nplus1.yaml` | EU 2-gang | Właściciel dla dwóch paneli |
| `txu-espnow-extra-remote.yaml` | EU 4-gang | L1 zdalne, L2–L4 lokalne |
| `txu-espnow-extra-mirror.yaml` | EU 4-gang | L1 zdalne z fizycznym lustrem, L2–L4 lokalne |

Wybierz po jednym profilu na fizyczne urządzenie. Dwa profile właściciela i dwa profile dodatkowego panelu są wariantami alternatywnymi, a nie osobnymi urządzeniami.

## Instalacja i konfiguracja

**Zakres sprzętowy:** wersje EU z przetestowanym mapowaniem GPIO ESP32. Nie zweryfikowano wersji US ani wszystkich rewizji płyt. Projekt dotyczy oprogramowania, nie instalacji elektrycznej. Błędne przypisanie GPIO może niespodziewanie uruchomić odbiornik — prace przy napięciu sieciowym powierz odpowiednio wykwalifikowanej osobie.

W instalacji referencyjnej używano ESPHome **2026.12.3** oraz ESP-IDF 6.1.1. Inne wersje wymagają sprawdzenia.

1. Skopiuj repozytorium z katalogami `packages/` i `my_components/` do katalogu konfiguracji ESPHome.
2. Utwórz własny `secrets.yaml` na podstawie `secrets.example.yaml` (lub uzupełnij istniejący). Zastąp dane przykładowe własnymi hasłami, kluczami i współrzędnymi. Nie publikuj tego pliku.
3. Wybierz profil i dostosuj nazwy urządzeń. Przy ESP-NOW ustaw adresy MAC interfejsów Wi-Fi oraz nazwy partnerów. Węzły muszą korzystać z tego samego kanału radiowego.
4. Zwaliduj i skompiluj konfigurację przed wgrywaniem:

```sh
esphome config txu-1gang.yaml
esphome compile txu-1gang.yaml
```

5. Sprawdź mapę przekaźników swojej rewizji, zachowaj działający obraz do wycofania aktualizacji i skorzystaj z odpowiedniej procedury instalacyjnej ESPHome.

Repozytorium nie dostarcza prekompilowanych obrazów firmware. Przykładowe MAC i klucze w pliku przykładowych sekretów służą walidacji, nie produkcji.

## Domyślne czasy

| Parametr | Wartość |
|---|---:|
| Blokada dotyku | 150 ms |
| Impuls czujnika | 120 ms |
| Wibracja | 150 ms |
| Pełny okres nadawania ESP-NOW | 250 ms |
| Impuls komendy ESP-NOW | 600 ms |
| Timeout stanu zdalnego | 3000 ms |

Kolory, jasność i czasy można nadpisywać w sekcji `substitutions` urządzenia. Domyślne kolory to czerwony dla włączonego pola i niebieski dla podświetlenia lokalizacyjnego. Impuls czujnika powinien zakończyć się przed zwolnieniem blokady dotyku.

Gdy stan właściciela jest nieaktualny, pole zdalne odrzuca komendy i ukrywa wskazanie LED. Encja może zachować ostatnią znaną wartość; w trybie Mirror fizyczny przekaźnik również zachowuje ostatni stan do ponownej synchronizacji. Przy starcie Mirror jest wyłączony. To nie jest funkcja bezpieczeństwa ani system z gwarancją dostarczenia każdej komendy.

## Testy

Cztery urządzenia fizyczne — 1/4-gang standalone oraz para 2/3-gang — przeszły walidację, kompilację i testy po finalnych zmianach. Topologię trzech urządzeń i oba tryby dodatkowego panelu przetestowano na wcześniejszym etapie tej samej zunifikowanej architektury. Wszystkie **dziewięć publicznych profili** przeszło walidację i kompilację w ESPHome 2026.12.3 ([GitHub Actions](https://github.com/ozziemandias1987/sonoff-tx-ultimate-esphome/actions/runs/53153231459)). Nie deklarujemy ponownego fizycznego testu dokładnie tych publicznych, zanonimizowanych plików. Szczegóły w [matrycy walidacji](docs/validation.md).

## Autorstwo

Oryginalny komponent dotykowy zachowuje licencję MIT SmartHome yourself. Własne konfiguracje i wkłady autora projektu udostępniamy na licencji MIT. Dokładna rewizja pierwotnego komponentu nie jest znana.

Podziękowania dla **Roberta D. Sokolowskiego (SmartDOM.HELP)** za udostępnienie jego działającej konfiguracji TX Ultimate i wariantu komponentu dotykowego do konsultacji technicznej oraz porównania. Udostępnione pliki referencyjne nie wchodzą w skład repozytorium.

ChatGPT wspierał projektowanie architektury, refaktoryzację, programowanie, testy i dokumentację. Testy sprzętowe wykonał właściciel projektu.

[LICENSE](LICENSE) · [NOTICE](NOTICE.md) · [CONTRIBUTING](CONTRIBUTING.md)
