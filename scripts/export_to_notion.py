#!/usr/bin/env python3
"""
Export to Notion - BWS Kielce Montaż 2025
=========================================

Eksportuje harmonogram i zadania do Notion API.
"""

import json
import csv
import os
from datetime import datetime
from typing import Dict, List, Any

class NotionExporter:
    def __init__(self):
        self.notion_token = os.getenv('NOTION_TOKEN', '')
        self.database_id = os.getenv('NOTION_DATABASE_ID', '')
        
    def wczytaj_harmonogram(self, sciezka_csv: str) -> List[Dict]:
        """Wczytuje harmonogram z pliku CSV"""
        harmonogram = []
        try:
            with open(sciezka_csv, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    harmonogram.append(row)
            print(f"✅ Wczytano {len(harmonogram)} zadań z harmonogramu")
        except Exception as e:
            print(f"❌ Błąd wczytywania harmonogramu: {e}")
        return harmonogram
    
    def generuj_notion_pages(self, harmonogram: List[Dict]) -> List[Dict]:
        """Generuje strony Notion na podstawie harmonogramu"""
        pages = []
        
        for zadanie in harmonogram:
            page = {
                "parent": {"database_id": self.database_id},
                "properties": {
                    "Nazwa": {
                        "title": [
                            {
                                "text": {
                                    "content": zadanie['tytul']
                                }
                            }
                        ]
                    },
                    "Data": {
                        "date": {
                            "start": zadanie['data']
                        }
                    },
                    "Osoba": {
                        "select": {
                            "name": zadanie['osoba']
                        }
                    },
                    "Priorytet": {
                        "select": {
                            "name": zadanie['priorytet']
                        }
                    },
                    "Status": {
                        "select": {
                            "name": "Do wykonania"
                        }
                    },
                    "Czas rozpoczęcia": {
                        "rich_text": [
                            {
                                "text": {
                                    "content": zadanie['czas_start']
                                }
                            }
                        ]
                    },
                    "Czas zakończenia": {
                        "rich_text": [
                            {
                                "text": {
                                    "content": zadanie['czas_koniec']
                                }
                            }
                        ]
                    },
                    "Czas trwania": {
                        "number": int(zadanie['czas_trwania_min'])
                    },
                    "Zależności": {
                        "rich_text": [
                            {
                                "text": {
                                    "content": zadanie['zaleznosci'] if zadanie['zaleznosci'] else "Brak"
                                }
                            }
                        ]
                    }
                },
                "children": [
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": f"Zadanie: {zadanie['tytul']}"
                                    }
                                }
                            ]
                        }
                    },
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": f"Osoba odpowiedzialna: {zadanie['osoba']}"
                                    }
                                }
                            ]
                        }
                    },
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": f"Czas: {zadanie['czas_start']} - {zadanie['czas_koniec']}"
                                    }
                                }
                            ]
                        }
                    }
                ]
            }
            pages.append(page)
        
        return pages
    
    def eksportuj_do_notion(self, pages: List[Dict]) -> bool:
        """Eksportuje strony do Notion"""
        if not self.notion_token or not self.database_id:
            print("❌ Brak konfiguracji Notion (NOTION_TOKEN, NOTION_DATABASE_ID)")
            return False
        
        try:
            import requests
            
            headers = {
                "Authorization": f"Bearer {self.notion_token}",
                "Content-Type": "application/json",
                "Notion-Version": "2022-06-28"
            }
            
            for i, page in enumerate(pages):
                response = requests.post(
                    "https://api.notion.com/v1/pages",
                    headers=headers,
                    json=page
                )
                
                if response.status_code == 200:
                    print(f"✅ Eksportowano zadanie {i+1}/{len(pages)}")
                else:
                    print(f"❌ Błąd eksportu zadania {i+1}: {response.status_code}")
            
            return True
            
        except ImportError:
            print("❌ Brak biblioteki requests. Zainstaluj: pip install requests")
            return False
        except Exception as e:
            print(f"❌ Błąd eksportu: {e}")
            return False
    
    def generuj_instrukcje_notion(self) -> str:
        """Generuje instrukcje konfiguracji Notion"""
        instrukcje = """
# 📋 Instrukcje Eksportu do Notion

## 1. Konfiguracja Notion API

### Krok 1: Utwórz Integration
1. Przejdź do https://www.notion.so/my-integrations
2. Kliknij "New integration"
3. Nazwij integration "BWS Kielce Montaż"
4. Wybierz workspace
5. Skopiuj "Internal Integration Token"

### Krok 2: Utwórz Bazę Danych
1. W Notion utwórz nową bazę danych
2. Dodaj następujące kolumny:
   - **Nazwa** (Title)
   - **Data** (Date)
   - **Osoba** (Select: Natalia, Dorota, Dominika, Maja, Bartek, Norbert)
   - **Priorytet** (Select: WYSOKI, ŚREDNI, NISKI)
   - **Status** (Select: Do wykonania, W trakcie, Ukończone)
   - **Czas rozpoczęcia** (Text)
   - **Czas zakończenia** (Text)
   - **Czas trwania** (Number)
   - **Zależności** (Text)

### Krok 3: Udostępnij Bazę Danych
1. W bazie danych kliknij "Share"
2. Dodaj swoją integration
3. Skopiuj ID bazy danych z URL

## 2. Konfiguracja Zmiennych Środowiskowych

Ustaw następujące zmienne środowiskowe:

```bash
export NOTION_TOKEN="your_integration_token_here"
export NOTION_DATABASE_ID="your_database_id_here"
```

## 3. Uruchomienie Eksportu

```bash
python scripts/export_to_notion.py
```

## 4. Struktura Bazy Danych w Notion

### Właściwości (Properties):
- **Nazwa**: Tytuł zadania
- **Data**: Data wykonania
- **Osoba**: Osoba odpowiedzialna
- **Priorytet**: Priorytet zadania
- **Status**: Status wykonania
- **Czas rozpoczęcia**: Godzina rozpoczęcia
- **Czas zakończenia**: Godzina zakończenia
- **Czas trwania**: Czas w minutach
- **Zależności**: Zależności od innych zadań

### Widoki (Views):
- **Kalendarz**: Widok kalendarzowy zadań
- **Lista**: Lista wszystkich zadań
- **Według osoby**: Filtrowanie według osoby
- **Według priorytetu**: Filtrowanie według priorytetu
- **Według statusu**: Filtrowanie według statusu

## 5. Automatyzacja

Możesz skonfigurować automatyczny eksport:
1. Dodaj skrypt do cron (Linux/Mac)
2. Użyj Task Scheduler (Windows)
3. Skonfiguruj GitHub Actions

## 6. Rozwiązywanie Problemów

### Błąd: "Unauthorized"
- Sprawdź czy NOTION_TOKEN jest poprawny
- Sprawdź czy integration ma dostęp do bazy danych

### Błąd: "Database not found"
- Sprawdź czy NOTION_DATABASE_ID jest poprawny
- Sprawdź czy integration ma dostęp do bazy danych

### Błąd: "Invalid property"
- Sprawdź czy struktura bazy danych jest poprawna
- Sprawdź czy wszystkie wymagane kolumny istnieją
"""
        return instrukcje

def main():
    """Główna funkcja"""
    exporter = NotionExporter()
    
    print("🚀 Export to Notion - BWS Kielce Montaż 2025")
    print("=" * 50)
    
    # Ścieżki
    sciezka_csv = "data/harmonogram.csv"
    sciezka_instrukcji = "docs/08_NOTION_SETUP.md"
    
    # Sprawdź czy harmonogram istnieje
    if not os.path.exists(sciezka_csv):
        print(f"❌ Brak pliku harmonogramu: {sciezka_csv}")
        print("Uruchom najpierw: python scripts/generator_harmonogramu.py")
        return
    
    # Wczytaj harmonogram
    harmonogram = exporter.wczytaj_harmonogram(sciezka_csv)
    
    if not harmonogram:
        print("❌ Brak danych do eksportu")
        return
    
    # Generuj strony Notion
    pages = exporter.generuj_notion_pages(harmonogram)
    
    # Eksportuj do Notion
    if exporter.eksportuj_do_notion(pages):
        print(f"✅ Pomyślnie wyeksportowano {len(pages)} zadań do Notion")
    else:
        print("❌ Eksport nie powiódł się")
        print("Sprawdź konfigurację Notion API")
    
    # Generuj instrukcje
    instrukcje = exporter.generuj_instrukcje_notion()
    
    # Zapisz instrukcje
    with open(sciezka_instrukcji, 'w', encoding='utf-8') as f:
        f.write(instrukcje)
    
    print(f"✅ Zapisano instrukcje do {sciezka_instrukcji}")

if __name__ == "__main__":
    main()
