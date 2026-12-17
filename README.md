# Minutnik (Home Assistant)

🇵🇱 Polski · 🇬🇧 [English below](#english)

Minutnik, który po odliczeniu **włącza, wyłącza albo przełącza wybraną encję**
(światło, gniazdko, wentylator, zawór... cokolwiek, co obsługuje `homeassistant.turn_on/turn_off/toggle`).
Konfiguracja w GUI, każdy minutnik to osobny wpis i osobne urządzenie.

> Kod napisał **Claude** (model AI Anthropic) dla @JackoKic. Licencja MIT.

## Jak działa

Po dodaniu integracji (*Ustawienia → Urządzenia i usługi → Dodaj integrację → Minutnik*) podajesz tylko
nazwę. Resztę (czas, akcję i encję do przełączenia) ustawiasz w encjach minutnika, także z dashboardu. Dostajesz:

| Encja | Do czego |
|---|---|
| **Godziny / Minuty / Sekundy** (`number`) | czas odliczania, można zmieniać z dashboardu i automatyzacji |
| **Akcja** (`select`) | Włącz / Wyłącz / Przełącz |
| **Encja docelowa** (`select`) | encja do przełączenia: lista światła, przełączniki, wentylatory, `input_boolean`, rolety, zamki, klimatyzacja, odtwarzacze, skrypty, automatyzacje i inne |
| **Start**, **Anuluj** (`button`) | uruchamia i przerywa odliczanie |
| **Stan** (`sensor`) | Bezczynny / Odlicza (atrybuty: encja docelowa, akcja) |
| **Koniec odliczania** (`sensor`, timestamp) | moment zakończenia; dashboard pokazuje licznik wstecz |

Start bez wybranej encji docelowej zwraca błąd.

- Odliczanie **przetrwa restart HA**. Jeśli minutnik zdążył wygasnąć, gdy HA był wyłączony,
  akcja wykona się zaraz po starcie.
- Start przy czasie 0 zwraca błąd. Ponowny Start przy działającym minutniku zaczyna odliczanie od nowa.

## Karta na dashboard

Gotowa karta (licznik, pola czasu, wybór akcji i encji, Start/Anuluj): [JackoKic/ha-custom-timer-ui](https://github.com/JackoKic/ha-custom-timer-ui).

## Instalacja

HACS → ⋮ → *Custom repositories* → `https://github.com/JackoKic/ha-custom-timer` (Integration) → zainstaluj → **pełny restart HA**,
albo skopiuj `custom_components/minutnik` do `/config/custom_components/`.

## Przykład (automatyzacja)

```yaml
actions:
  - action: number.set_value
    target: { entity_id: number.minutnik_minuty }
    data: { value: 10 }
  - action: button.press
    target: { entity_id: button.minutnik_start }
```

(Dokładne nazwy encji sprawdź w *Encje*; zależą od nazwy minutnika i języka HA.)

---

## English

A timer that **turns on, turns off or toggles an entity** when it finishes (anything that supports
`homeassistant.turn_on/turn_off/toggle`). UI setup; each timer is its own config entry and device.

Entities per timer: Hours/Minutes/Seconds (`number`), Action (`select`: turn on/off/toggle), Target entity (`select`),
Start and Cancel (`button`), Status and Ends-at (`sensor`). Setup only asks for a name; everything else is set on the entities.
A running timer survives Home Assistant restarts; if it expired while HA was down, the action runs right after startup.

Install via HACS custom repository (`https://github.com/JackoKic/ha-custom-timer`) or copy `custom_components/minutnik`; restart HA.

Written by **Claude** (Anthropic's AI model) for @JackoKic. MIT licensed.
