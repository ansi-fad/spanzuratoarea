import collections  # importăm modulul collections pentru a folosi Counter (numără literele)

# funcție care compară două litere fără să țină cont de majuscule sau diacritice
def aceeasi_litera(l1, l2):  # definim funcția cu doi parametri: l1 și l2
    return l1.lower() == l2.lower()  # comparăm literele după ce le transformăm în litere mici


# funcție care citește jocurile dintr-un fișier text
def citeste_jocuri(nume_fisier):  # definim funcția cu un parametru: numele fișierului
    jocuri = []  # listă în care vom stoca jocurile valide
    linii_invalide = []  # listă pentru linii care nu respectă formatul

    try:  # încercăm să deschidem fișierul
        with open(nume_fisier, "r", encoding="utf-8") as f:  # deschidem fișierul pentru citire
            for nr_linie, linie in enumerate(f, start=1):  # parcurgem fiecare linie din fișier
                bucati = linie.strip().split(',')  # separăm linia după virgule
                if len(bucati) != 3:  # verificăm dacă sunt exact 3 câmpuri
                    linii_invalide.append((nr_linie, linie.strip(), "număr greșit de câmpuri"))  # salvăm linia invalidă
                    continue  # trecem la următoarea linie

                id_joc, pattern_init, cuvant_corect = bucati  # despachetăm valorile din listă
                id_joc = id_joc.strip()  # eliminăm spațiile de la început/sfârșit
                pattern_init = pattern_init.strip()  # idem pentru pattern
                cuvant_corect = cuvant_corect.strip()  # idem pentru cuvântul țintă

                if len(pattern_init) != len(cuvant_corect):  # verificăm dacă lungimile se potrivesc
                    linii_invalide.append((nr_linie, linie.strip(), "lungimi diferite"))  # adăugăm linia la erori
                    continue  # trecem mai departe

                jocuri.append({  # adăugăm un dicționar cu informațiile jocului
                    "id": id_joc,  # id-ul jocului
                    "pattern": pattern_init,  # patternul inițial
                    "cuvant": cuvant_corect  # cuvântul corect
                })

        return jocuri, linii_invalide  # returnăm listele (jocuri valide și invalide)

    except FileNotFoundError:  # dacă fișierul nu există
        print(f"Fișierul '{nume_fisier}' nu a fost găsit.")  # afișăm un mesaj de eroare
        return [], []  # returnăm liste goale


# funcție care filtrează cuvintele candidate pe baza pattern-ului
def filtreaza_cuvinte(lista_cuvinte, pattern, litere_bune, litere_gresite):  # definim funcția cu parametrii necesari
    rezultat = []  # listă pentru cuvintele care trec filtrul
    for cuv in lista_cuvinte:  # parcurgem fiecare cuvânt
        ok = True  # presupunem că este bun
        for i, ch in enumerate(pattern):  # parcurgem fiecare literă din pattern
            if ch != '*' and cuv[i].lower() != ch.lower():  # dacă patternul are o literă care nu corespunde
                ok = False  # nu e bun
                break  # ieșim din buclă
            if ch == '*' and cuv[i].lower() in litere_bune:  # dacă în loc de * apare o literă deja ghicită
                ok = False  # nu e bun
                break  # ieșim din buclă
        if ok and all(g not in cuv.lower() for g in litere_gresite):  # verificăm dacă nu conține litere greșite
            rezultat.append(cuv)  # adăugăm cuvântul valid
    return rezultat  # returnăm lista filtrată


# funcția care rezolvă un singur joc
def rezolva_joc(pattern_init, cuvant_tinta, dictionar):  # definim funcția cu parametrii
    pattern = list(pattern_init)  # transformăm patternul într-o listă de caractere
    litere_bune = set(ch.lower() for ch in pattern if ch != '*')  # set de litere deja cunoscute
    litere_gresite = set()  # set de litere greșite
    incercari = 0  # contor pentru încercări
    incercari_facute = []  # listă cu literele încercate

    posibile = [w for w in dictionar if len(w) == len(pattern)]  # filtrăm cuvintele de aceeași lungime

    while '*' in pattern:  # continuăm cât timp mai sunt litere necunoscute
        posibile = filtreaza_cuvinte(posibile, pattern, litere_bune, litere_gresite)  # aplicăm filtrul
        if not posibile:  # dacă nu mai există candidați
            break  # ieșim din buclă

        counter = collections.Counter()  # creăm un contor de litere
        for w in posibile:  # pentru fiecare cuvânt candidat
            for i, ch in enumerate(w):  # parcurgem literele
                if pattern[i] == '*':  # doar pozițiile necunoscute
                    counter[ch.lower()] += 1  # incrementăm frecvența literei

        if not counter:  # dacă nu există litere noi
            break  # ieșim

        litera_curenta = counter.most_common(1)[0][0]  # alegem cea mai frecventă literă
        incercari = incercari + 1  # incrementăm numărul de încercări
        incercari_facute.append(litera_curenta)  # adăugăm litera la lista încercărilor
        gasit = False  # presupunem că litera nu e bună

        for i, ch in enumerate(cuvant_tinta):  # parcurgem cuvântul țintă
            if aceeasi_litera(litera_curenta, ch):  # dacă litera se potrivește
                pattern[i] = cuvant_tinta[i]  # actualizăm patternul
                gasit = True  # marcăm că am găsit o literă

        if gasit:  # dacă am ghicit o literă
            litere_bune.add(litera_curenta)  # o adăugăm în setul de litere bune
        else:  # altfel
            litere_gresite.add(litera_curenta)  # o adăugăm în setul de litere greșite

    cuvant_final = ''.join(pattern)  # reconstruim cuvântul final
    status = "OK" if cuvant_final.lower() == cuvant_tinta.lower() else "FAIL"  # verificăm dacă s-a ghicit corect

    return {  # returnăm un dicționar cu rezultatele
        "incercari": incercari,  # numărul de încercări
        "cuvant_final": cuvant_final,  # cuvântul descoperit
        "status": status,  # statusul jocului
        "litere_incer": ' '.join(incercari_facute)  # lista literelor încercate
    }


# funcția principală a programului
def main():  # definim funcția principală
    fisier_intrare = "jocuri.txt"  # numele fișierului de intrare
    fisier_iesire = "rezultate.txt"  # numele fișierului de ieșire

    jocuri, invalide = citeste_jocuri(fisier_intrare)  # citim jocurile din fișier

    if invalide:  # dacă avem linii invalide
        print("Au fost găsite linii invalide:")  # afișăm un mesaj
        for nr, linie, motiv in invalide:  # parcurgem fiecare linie invalidă
            print(f"Linia {nr}: '{linie}' -> {motiv}")  # afișăm detaliile

    toate_cuvintele = [j["cuvant"] for j in jocuri]  # extragem toate cuvintele din jocuri
    rezultate = []  # listă pentru rezultatele finale
    total_incercari = 0  # contor total de încercări

    for joc in jocuri:  # parcurgem fiecare joc
        r = rezolva_joc(joc["pattern"], joc["cuvant"], toate_cuvintele)  # apelăm funcția de rezolvare
        linie_out = f"{joc['id']},{r['incercari']},{r['cuvant_final']},{r['status']},{r['litere_incer']}"  # formăm linia de output
        rezultate.append(linie_out)  # adăugăm în listă
        total_incercari += r['incercari']  # adunăm numărul de încercări

    with open(fisier_iesire, "w", encoding="utf-8") as fout:  # deschidem fișierul pentru scriere
        fout.write("id,incercari,cuvant_final,status,litere_incer\n")  # scriem antetul
        for linie in rezultate:  # parcurgem fiecare rezultat
            fout.write(linie + "\n")  # scriem în fișier

    print(f"\nRezultatele au fost salvate în '{fisier_iesire}'.")  # mesaj de confirmare
    print(f"Total încercări: {total_incercari}")  # afișăm totalul încercărilor
    if total_incercari > 1200:  # dacă depășește un prag
        print("⚠️ Atenție: prea multe încercări!")  # mesaj de avertizare


if __name__ == "__main__":  # verificăm dacă rulăm direct fișierul
    main()  # apelăm funcția principală
