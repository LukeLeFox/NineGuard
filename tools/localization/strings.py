#!/usr/bin/env python3
"""Tabella delle traduzioni dell'app NineGuard e generatore dei .strings.

Uso (dalla root del progetto):
  python3 tools/localization/strings.py check     # verifica chiavi e formati
  python3 tools/localization/strings.py generate  # scrive Resources/*.lproj

La chiave e' il testo italiano usato nel codice con NGL(@"..."). I file
generati sono plist binari (come quelli prodotti da Xcode), letti da
NSBundle su iOS 9. Ogni traduzione deve avere gli stessi segnaposto
(%@, %ld, %lu, %lld) della chiave, nello stesso ordine.
"""
import os
import plistlib
import re
import sys

LANGS = ("it", "en", "fr", "de", "es")
DOT = "·"

# (italiano = chiave, inglese, francese, tedesco, spagnolo)
TABLE = [
    # Schermata principale
    ("WireGuard 2.0 per iOS 9",
     "WireGuard 2.0 for iOS 9",
     "WireGuard 2.0 pour iOS 9",
     "WireGuard 2.0 für iOS 9",
     "WireGuard 2.0 para iOS 9"),
    ("Importa QR WireGuard",
     "Import WireGuard QR",
     "Importer un QR WireGuard",
     "WireGuard-QR importieren",
     "Importar QR de WireGuard"),
    ("Verifica daemon 2.0",
     "Check daemon 2.0",
     "Vérifier le daemon 2.0",
     "Daemon 2.0 prüfen",
     "Comprobar daemon 2.0"),
    ("Connetti", "Connect", "Connecter", "Verbinden", "Conectar"),
    ("Disconnetti", "Disconnect", "Déconnecter", "Trennen", "Desconectar"),
    ("Attendere...", "Please wait...", "Patientez...", "Bitte warten...",
     "Espere..."),
    ("Rimuovi profilo WireGuard 2.0",
     "Remove WireGuard 2.0 profile",
     "Supprimer le profil WireGuard 2.0",
     "WireGuard-2.0-Profil entfernen",
     "Eliminar perfil WireGuard 2.0"),
    ("Test Keychain", "Keychain test", "Test du trousseau",
     "Schlüsselbund-Test", "Prueba del llavero"),
    ("Verifica IP pubblico", "Check public IP", "Vérifier l'IP publique",
     "Öffentliche IP prüfen", "Comprobar IP pública"),
    ("IP pubblico: non verificato",
     "Public IP: not checked",
     "IP publique : non vérifiée",
     "Öffentliche IP: nicht geprüft",
     "IP pública: sin comprobar"),
    ("Verifica IP pubblico in corso...",
     "Checking public IP...",
     "Vérification de l'IP publique...",
     "Öffentliche IP wird geprüft...",
     "Comprobando la IP pública..."),
    ("IPv4 pubblico: %@", "Public IPv4: %@", "IPv4 publique : %@",
     "Öffentliche IPv4: %@", "IPv4 pública: %@"),
    ("Test IP: %@", "IP test: %@", "Test IP : %@", "IP-Test: %@",
     "Prueba de IP: %@"),

    # Daemon
    ("Daemon 2.0 autenticato", "Daemon 2.0 authenticated",
     "Daemon 2.0 authentifié", "Daemon 2.0 authentifiziert",
     "Daemon 2.0 autenticado"),
    ("Daemon 2.0 autenticato.\n%@", "Daemon 2.0 authenticated.\n%@",
     "Daemon 2.0 authentifié.\n%@", "Daemon 2.0 authentifiziert.\n%@",
     "Daemon 2.0 autenticado.\n%@"),
    ("Daemon 2.0: %@", "Daemon 2.0: %@", "Daemon 2.0 : %@",
     "Daemon 2.0: %@", "Daemon 2.0: %@"),
    ("Demone 2.0: %@", "Daemon 2.0: %@", "Daemon 2.0 : %@",
     "Daemon 2.0: %@", "Daemon 2.0: %@"),
    ("Verifica daemon 2.0...", "Checking daemon 2.0...",
     "Vérification du daemon 2.0...", "Daemon 2.0 wird geprüft...",
     "Comprobando daemon 2.0..."),
    ("risposta non valida", "invalid response", "réponse non valide",
     "ungültige Antwort", "respuesta no válida"),
    ("errore sconosciuto", "unknown error", "erreur inconnue",
     "unbekannter Fehler", "error desconocido"),
    ("Comando daemon non consentito", "Daemon command not allowed",
     "Commande du daemon non autorisée", "Daemon-Befehl nicht erlaubt",
     "Comando del daemon no permitido"),
    ("Impossibile creare il segreto IPC", "Unable to create the IPC secret",
     "Impossible de créer le secret IPC",
     "IPC-Geheimnis kann nicht erstellt werden",
     "No se puede crear el secreto IPC"),
    ("Demone non raggiungibile o autenticazione fallita",
     "Daemon unreachable or authentication failed",
     "Daemon injoignable ou échec de l'authentification",
     "Daemon nicht erreichbar oder Authentifizierung fehlgeschlagen",
     "Daemon inaccesible o autenticación fallida"),

    # Profilo
    ("Verifica stato profilo VPN...", "Checking VPN profile status...",
     "Vérification du profil VPN...", "VPN-Profilstatus wird geprüft...",
     "Comprobando el perfil VPN..."),
    ("Profilo WireGuard 2.0 salvato nel Keychain.",
     "WireGuard 2.0 profile saved in the Keychain.",
     "Profil WireGuard 2.0 enregistré dans le trousseau.",
     "WireGuard-2.0-Profil im Schlüsselbund gespeichert.",
     "Perfil WireGuard 2.0 guardado en el llavero."),
    ("Profilo 2.0 non leggibile dal Keychain (%ld)",
     "Profile 2.0 not readable from the Keychain (%ld)",
     "Profil 2.0 illisible dans le trousseau (%ld)",
     "Profil 2.0 im Schlüsselbund nicht lesbar (%ld)",
     "Perfil 2.0 no legible en el llavero (%ld)"),
    ("Lettura profilo", "Reading profile", "Lecture du profil",
     "Profil lesen", "Lectura del perfil"),
    ("Nessun profilo VPN configurato.", "No VPN profile configured.",
     "Aucun profil VPN configuré.", "Kein VPN-Profil eingerichtet.",
     "No hay ningún perfil VPN configurado."),
    ("Trovati piu profili NineGuard: selezione necessaria",
     "Several NineGuard profiles found: a selection is required",
     "Plusieurs profils NineGuard trouvés : sélection nécessaire",
     "Mehrere NineGuard-Profile gefunden: Auswahl erforderlich",
     "Varios perfiles de NineGuard encontrados: hay que elegir uno"),
    ("(vuoto)", "(empty)", "(vide)", "(leer)", "(vacío)"),
    ("(senza nome)", "(unnamed)", "(sans nom)", "(ohne Namen)",
     "(sin nombre)"),
    ("Profilo VPN presente.\nProvider: %@\nNome: %@",
     "VPN profile present.\nProvider: %@\nName: %@",
     "Profil VPN présent.\nFournisseur : %@\nNom : %@",
     "VPN-Profil vorhanden.\nAnbieter: %@\nName: %@",
     "Perfil VPN presente.\nProveedor: %@\nNombre: %@"),
    ("QR non valido: %@", "Invalid QR: %@", "QR non valide : %@",
     "Ungültiger QR-Code: %@", "QR no válido: %@"),
    ("Salvataggio fallito: %@", "Saving failed: %@",
     "Échec de l'enregistrement : %@", "Speichern fehlgeschlagen: %@",
     "Error al guardar: %@"),
    ("Profilo WireGuard 2.0 salvato (%lu peer).",
     "WireGuard 2.0 profile saved (%lu peer(s)).",
     "Profil WireGuard 2.0 enregistré (%lu pair(s)).",
     "WireGuard-2.0-Profil gespeichert (%lu Peer(s)).",
     "Perfil WireGuard 2.0 guardado (%lu par(es))."),
    ("Configurazione non codificabile", "Configuration cannot be encoded",
     "Configuration impossible à encoder",
     "Konfiguration nicht kodierbar",
     "La configuración no se puede codificar"),
    ("Salvataggio Keychain fallito", "Keychain save failed",
     "Échec de l'enregistrement dans le trousseau",
     "Speichern im Schlüsselbund fehlgeschlagen",
     "Error al guardar en el llavero"),
    ("Arresto tunnel e rimozione profilo...",
     "Stopping tunnel and removing profile...",
     "Arrêt du tunnel et suppression du profil...",
     "Tunnel wird gestoppt und Profil entfernt...",
     "Deteniendo el túnel y eliminando el perfil..."),
    ("Tunnel fermato, profilo WireGuard 2.0 rimosso.",
     "Tunnel stopped, WireGuard 2.0 profile removed.",
     "Tunnel arrêté, profil WireGuard 2.0 supprimé.",
     "Tunnel gestoppt, WireGuard-2.0-Profil entfernt.",
     "Túnel detenido, perfil WireGuard 2.0 eliminado."),
    ("Profilo rimosso. Attenzione: arresto tunnel non confermato dal daemon.",
     "Profile removed. Warning: the daemon did not confirm the tunnel stop.",
     "Profil supprimé. Attention : le daemon n'a pas confirmé l'arrêt du tunnel.",
     "Profil entfernt. Achtung: Der Daemon hat das Stoppen des Tunnels nicht bestätigt.",
     "Perfil eliminado. Atención: el daemon no ha confirmado la detención del túnel."),
    ("Rimozione profilo fallita (%ld)", "Profile removal failed (%ld)",
     "Échec de la suppression du profil (%ld)",
     "Entfernen des Profils fehlgeschlagen (%ld)",
     "Error al eliminar el perfil (%ld)"),

    # Connessione
    ("Nessun profilo: importa prima un QR.",
     "No profile: import a QR first.",
     "Aucun profil : importez d'abord un QR.",
     "Kein Profil: Bitte zuerst einen QR-Code importieren.",
     "No hay perfil: importa primero un QR."),
    ("Avvio tunnel...", "Starting tunnel...", "Démarrage du tunnel...",
     "Tunnel wird gestartet...", "Iniciando el túnel..."),
    ("Avvio fallito.", "Start failed.", "Échec du démarrage.",
     "Start fehlgeschlagen.", "Error al iniciar."),
    ("Rete non configurata, tunnel fermato.",
     "Network not configured, tunnel stopped.",
     "Réseau non configuré, tunnel arrêté.",
     "Netzwerk nicht eingerichtet, Tunnel gestoppt.",
     "Red no configurada, túnel detenido."),
    ("Connesso: %@.\n%@.", "Connected: %@.\n%@.", "Connecté : %@.\n%@.",
     "Verbunden: %@.\n%@.", "Conectado: %@.\n%@."),
    ("tutto il traffico IPv4 nel tunnel", "all IPv4 traffic through the tunnel",
     "tout le trafic IPv4 dans le tunnel",
     "gesamter IPv4-Verkehr durch den Tunnel",
     "todo el tráfico IPv4 por el túnel"),
    ("solo le reti del profilo", "only the profile's networks",
     "uniquement les réseaux du profil", "nur die Netze des Profils",
     "solo las redes del perfil"),
    ("DNS di sistema", "System DNS", "DNS du système", "System-DNS",
     "DNS del sistema"),
    ("DNS della VPN", "VPN DNS", "DNS du VPN", "VPN-DNS", "DNS de la VPN"),
    ("DNS di sistema (profilo non full)",
     "System DNS (profile is not full tunnel)",
     "DNS du système (profil sans tunnel complet)",
     "System-DNS (Profil ohne Volltunnel)",
     "DNS del sistema (el perfil no es de túnel completo)"),
    ("Disconnessione...", "Disconnecting...", "Déconnexion...",
     "Verbindung wird getrennt...", "Desconectando..."),
    ("Disconnesso.", "Disconnected.", "Déconnecté.", "Getrennt.",
     "Desconectado."),
    ("In attesa di handshake", "Waiting for handshake",
     "En attente du handshake", "Warte auf Handshake",
     "Esperando el handshake"),
    ("Handshake %lld s fa", "Handshake %lld s ago",
     "Handshake il y a %lld s", "Handshake vor %lld s",
     "Handshake hace %lld s"),
    ("Handshake %lld min fa", "Handshake %lld min ago",
     "Handshake il y a %lld min", "Handshake vor %lld min",
     "Handshake hace %lld min"),
    (" " + DOT + " rete assente", " " + DOT + " no network",
     " " + DOT + " aucun réseau", " " + DOT + " kein Netzwerk",
     " " + DOT + " sin red"),
    (" " + DOT + " cambio rete...", " " + DOT + " network change...",
     " " + DOT + " changement de réseau...",
     " " + DOT + " Netzwerkwechsel...",
     " " + DOT + " cambio de red..."),
    ("Tunnel fermato dal daemon: dopo il cambio rete il server VPN non era "
     "raggiungibile in modo sicuro.",
     "Tunnel stopped by the daemon: after the network change the VPN server "
     "could not be reached safely.",
     "Tunnel arrêté par le daemon : après le changement de réseau, le "
     "serveur VPN n'était pas joignable de façon sûre.",
     "Tunnel vom Daemon gestoppt: Nach dem Netzwerkwechsel war der "
     "VPN-Server nicht sicher erreichbar.",
     "Túnel detenido por el daemon: tras el cambio de red, el servidor VPN "
     "no era accesible de forma segura."),
    ("Tunnel non piu' attivo.", "Tunnel no longer active.",
     "Le tunnel n'est plus actif.", "Tunnel nicht mehr aktiv.",
     "El túnel ya no está activo."),

    # Test Keychain
    ("Verifica Keychain...", "Checking Keychain...",
     "Vérification du trousseau...", "Schlüsselbund wird geprüft...",
     "Comprobando el llavero..."),
    ("Scrittura fallita (%ld)", "Write failed (%ld)",
     "Échec de l'écriture (%ld)", "Schreiben fehlgeschlagen (%ld)",
     "Error de escritura (%ld)"),
    ("Lettura fallita (%ld)", "Read failed (%ld)",
     "Échec de la lecture (%ld)", "Lesen fehlgeschlagen (%ld)",
     "Error de lectura (%ld)"),
    ("Aggiornamento fallito (%ld)", "Update failed (%ld)",
     "Échec de la mise à jour (%ld)", "Aktualisierung fehlgeschlagen (%ld)",
     "Error al actualizar (%ld)"),
    ("Verifica aggiornamento fallita (%ld)", "Update check failed (%ld)",
     "Échec de la vérification de la mise à jour (%ld)",
     "Prüfung der Aktualisierung fehlgeschlagen (%ld)",
     "Error al verificar la actualización (%ld)"),
    ("Cancellazione fallita (%ld)", "Deletion failed (%ld)",
     "Échec de la suppression (%ld)", "Löschen fehlgeschlagen (%ld)",
     "Error al borrar (%ld)"),
    ("Verifica cancellazione fallita (%ld)", "Deletion check failed (%ld)",
     "Échec de la vérification de la suppression (%ld)",
     "Prüfung des Löschens fehlgeschlagen (%ld)",
     "Error al verificar el borrado (%ld)"),
    ("Keychain OK: 4 test superati", "Keychain OK: 4 tests passed",
     "Trousseau OK : 4 tests réussis", "Schlüsselbund OK: 4 Tests bestanden",
     "Llavero OK: 4 pruebas superadas"),

    # Scanner QR
    ("Annulla", "Cancel", "Annuler", "Abbrechen", "Cancelar"),
    ("Fotocamera non disponibile", "Camera not available",
     "Appareil photo indisponible", "Kamera nicht verfügbar",
     "Cámara no disponible"),
    ("Controlla i permessi fotocamera di NineGuard.",
     "Check NineGuard's camera permission.",
     "Vérifiez l'autorisation d'accès à l'appareil photo de NineGuard.",
     "Prüfe die Kamera-Berechtigung von NineGuard.",
     "Revisa el permiso de cámara de NineGuard."),

    # Verifica IP pubblico
    ("Risposta HTTP non valida", "Invalid HTTP response",
     "Réponse HTTP non valide", "Ungültige HTTP-Antwort",
     "Respuesta HTTP no válida"),
    ("Risposta IP non valida", "Invalid IP response", "Réponse IP non valide",
     "Ungültige IP-Antwort", "Respuesta IP no válida"),
    ("IPv4 non riconosciuto", "IPv4 not recognized", "IPv4 non reconnue",
     "IPv4 nicht erkannt", "IPv4 no reconocida"),

    # Parser profilo (errori mostrati dopo la scansione)
    ("Dimensione configurazione non valida", "Invalid configuration size",
     "Taille de configuration non valide", "Ungültige Konfigurationsgröße",
     "Tamaño de configuración no válido"),
    ("Sezione Interface duplicata", "Duplicate Interface section",
     "Section Interface en double", "Doppelter Interface-Abschnitt",
     "Sección Interface duplicada"),
    ("Sezione Peer non valida", "Invalid Peer section",
     "Section Peer non valide", "Ungültiger Peer-Abschnitt",
     "Sección Peer no válida"),
    ("Sintassi alla riga %ld", "Syntax error on line %ld",
     "Erreur de syntaxe à la ligne %ld", "Syntaxfehler in Zeile %ld",
     "Error de sintaxis en la línea %ld"),
    ("Parametro non supportato o duplicato alla riga %ld",
     "Unsupported or duplicate parameter on line %ld",
     "Paramètre non pris en charge ou en double à la ligne %ld",
     "Nicht unterstützter oder doppelter Parameter in Zeile %ld",
     "Parámetro no admitido o duplicado en la línea %ld"),
    ("Interface incompleta o chiave privata non valida",
     "Incomplete Interface or invalid private key",
     "Interface incomplète ou clé privée non valide",
     "Interface unvollständig oder privater Schlüssel ungültig",
     "Interface incompleta o clave privada no válida"),
    ("Peer incompleto o chiave pubblica non valida",
     "Incomplete Peer or invalid public key",
     "Peer incomplet ou clé publique non valide",
     "Peer unvollständig oder öffentlicher Schlüssel ungültig",
     "Peer incompleto o clave pública no válida"),
    ("PresharedKey non valida", "Invalid PresharedKey",
     "PresharedKey non valide", "Ungültiger PresharedKey",
     "PresharedKey no válida"),
]

SOURCES = ("main.m", "NGWGConfigParser.m", "NGQRScanner.m",
           "NGPublicIPChecker.m", "NGDaemonClient.m", "NGProfileStore.m",
           "NGKeychainSelfTest.m")
FORMAT = re.compile(r"%(?:@|l{0,2}[dux])")
ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}


def objc_unescape(text):
    out, i = [], 0
    while i < len(text):
        c = text[i]
        if c == "\\" and i + 1 < len(text):
            n = text[i + 1]
            if n == "u":
                out.append(chr(int(text[i + 2:i + 6], 16)))
                i += 6
                continue
            out.append(ESCAPES.get(n, n))
            i += 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def source_keys(root):
    keys = set()
    pattern = re.compile(r'NGL\(@"((?:[^"\\]|\\.)*)"\)')
    for name in SOURCES:
        with open(os.path.join(root, name), encoding="utf-8") as f:
            for match in pattern.finditer(f.read()):
                keys.add(objc_unescape(match.group(1)))
    return keys


def check(root):
    problems = []
    table_keys = [row[0] for row in TABLE]
    seen = set()
    for row in TABLE:
        if len(row) != len(LANGS):
            problems.append("riga incompleta: %r" % (row[0],))
            continue
        if row[0] in seen:
            problems.append("chiave doppia: %r" % (row[0],))
        seen.add(row[0])
        expected = FORMAT.findall(row[0])
        for lang, text in zip(LANGS, row):
            if FORMAT.findall(text) != expected:
                problems.append("segnaposto diversi [%s]: %r" % (lang, text))
            if not text.strip():
                problems.append("vuota [%s]: %r" % (lang, row[0]))
    used = source_keys(root)
    for key in sorted(used - set(table_keys)):
        problems.append("chiave senza traduzione: %r" % key)
    for key in sorted(set(table_keys) - used):
        problems.append("traduzione non usata: %r" % key)
    return problems


def generate(root):
    for index, lang in enumerate(LANGS):
        folder = os.path.join(root, "Resources", lang + ".lproj")
        os.makedirs(folder, exist_ok=True)
        table = {row[0]: row[index] for row in TABLE}
        with open(os.path.join(folder, "Localizable.strings"), "wb") as f:
            plistlib.dump(table, f, fmt=plistlib.FMT_BINARY, sort_keys=True)
    return len(TABLE)


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    command = sys.argv[1] if len(sys.argv) > 1 else "check"
    problems = check(root)
    for problem in problems:
        print("L10N_PROBLEM", problem)
    if problems:
        print("L10N_CHECK=FAILED")
        return 1
    print("L10N_CHECK=OK KEYS=%d LANGS=%s" % (len(TABLE), ",".join(LANGS)))
    if command == "generate":
        print("L10N_GENERATED=%d" % generate(root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
