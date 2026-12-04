#ifndef NGLOCALIZATION_H
#define NGLOCALIZATION_H

#import <Foundation/Foundation.h>

/*
 * Testi visibili all'utente. La chiave e' il testo italiano: senza
 * traduzione (o nel daemon, che non ha .lproj) resta l'italiano.
 * Tabella e generazione: tools/localization/strings.py.
 */
#define NGL(text) NSLocalizedString(text, nil)

#endif
