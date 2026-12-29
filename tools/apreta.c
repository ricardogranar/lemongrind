// Compresor optimo del formato del juego (src/unp.inc es el descompresor).
// Uso: apreta entrada salida [antes vale]      Escribe el flujo y comprueba que descomprimido da lo mismo.
//      "antes" es lo que ya hay en la memoria justo delante del destino y "vale", un octeto por cada uno de esos: distinto de 0 si se
//      puede copiar de el (es fijo en todas las partidas). El descompresor no se entera: copia de mas atras del principio y ya esta.
//
// FORMATO. Bits (del alto al bajo, en octetos intercalados donde hacen falta) y octetos. Tramos de tres clases:
//   literales   [0] gamma(n) y n octetos
//   repetida    [0] gamma(n): n octetos copiados de la misma distancia que la vez anterior (solo tras literales)
//   nueva       [1] gamma(a) octeto(b) y el resto de gamma(n-1): distancia (a-1)*128 + (127 - b/2) + 1, longitud n >= 2
// El primer tramo es siempre de literales (con su [0]). Tras literales [0] es "repetida"; tras una copia, "literales".
// gamma(v): Elias gamma con los bits de control intercalados: por cada cifra tras la primera, un 0 y la cifra; al final, un 1.
// El bit bajo de b es ya el primer bit de control de la longitud. Asi cada tramo gasta un numero par de bits y el
// descompresor solo mira si se le ha acabado el octeto en los bits pares. a = 256 es el fin. n <= 256, distancia <= 32640.
// La distancia de partida es 1.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXO 32640
#define MAXN (1<<17)
#define ML 256
#ifndef PESO
#define PESO 1     // bits que se le suman a cada tramo al elegir: con 2 ocupa un 1,3 % mas y se descomprime un 4 % mas deprisa
#endif
typedef struct N { struct N *ant; int bits, fin, dist, usos; } N;      // tramo que acaba en "fin"; dist 0 = literales
static unsigned char d[MAXN], ok[MAXN], o[MAXN * 2]; static int n, P;
static N *lit[MAXO + 1], *cop[MAXO + 1], *mej[MAXN], *libre; static int lon[MAXO + 1], ml[ML + 1];
static int g(int v) { int b = 1; while (v > 1) { v >>= 1; b += 2; } return b; }
static N *nuevo(int bits, int fin, int dist, N *ant) {
  N *x = libre; if (x) { libre = x->ant; } else { static N *p; static int q; if (!q) { p = malloc(65536 * sizeof(N)); q = 65536; } x = p++; q--; }
  x->bits = bits; x->fin = fin; x->dist = dist; x->ant = ant; x->usos = 0; if (ant) ant->usos++; return x; }
static void suelta(N *x) { while (x && !--x->usos) { N *a = x->ant; x->ant = libre; libre = x; x = a; } }
static void pon(N **p, N *x) { x->usos++; if (*p) suelta(*p); *p = x; }
static int s, bi, bm;                                          // salida
static void bit(int v) { if (!bm) { bm = 128; bi = s++; o[bi] = 0; } if (v) o[bi] |= bm; bm >>= 1; }
static void gam(int v, int sin) { int i = 1; while (i * 2 <= v) i <<= 1; while (i >>= 1) { if (!sin) bit(0); sin = 0; bit((v & i) != 0); } if (!sin) bit(1); }
static unsigned char q[MAXN]; static int e, eb, ec;            // comprobacion
static int lb(void) { if (!ec) { eb = o[e++]; ec = 8; } ec--; return eb >> ec & 1; }
static int lg(int prim) { int v = 1; for (;;) { int c = prim >= 0 ? prim : lb(); prim = -1; if (c) return v; v = v * 2 + lb(); } }
static int deshaz(void) { int p = P, dist = 1, tras = 0, k; e = ec = 0;
  lb(); for (k = lg(-1); k--;) q[p++] = o[e++]; tras = 1;
  for (;;) { if (lb()) { int a = lg(-1); if (a == 256) return p; int b = o[e++]; dist = (a - 1) * 128 + (127 - (b >> 1)) + 1; k = lg(b & 1) + 1; }
    else if (tras) k = lg(-1); else { for (k = lg(-1); k--;) q[p++] = o[e++]; tras = 1; continue; }
    if (dist > p) return -1; while (k--) { if (!ok[p - dist]) return -1; q[p] = q[p - dist]; p++; } tras = 0; } }
int main(int c, char **v) {
  if (c < 3) return 1; FILE *f; memset(ok, 1, MAXN);
  if (c > 4) { if (!(f = fopen(v[3], "rb"))) return 1; P = fread(d, 1, MAXN / 2, f); fclose(f); if (!(f = fopen(v[4], "rb")) || fread(ok, 1, MAXN / 2, f) != P) return 1; fclose(f); }
  if (!(f = fopen(v[1], "rb"))) return 1; n = P + fread(d + P, 1, MAXN / 2 - 1, f); fclose(f); if (n == P) return 1;
  ml[2] = 2; pon(&cop[1], nuevo(-1, P - 1, 1, 0));
  for (int i = P; i < n; i++) {
    int hay = 2, mo = i < 1 ? 1 : i < MAXO ? i : MAXO;
    for (int k = 1; k <= mo; k++) {
      if (i > P && i >= k && ok[i - k] && d[i] == d[i - k]) {
        N *x = 0;
        if (lit[k]) { int L = i - lit[k]->fin; if (L <= ML) { x = nuevo(lit[k]->bits + 1 + PESO + g(L), i, k, lit[k]); } }
        int L = ++lon[k]; if (L > ML) L = ML;
        if (L > 1) {
          if (hay < L) { int b = mej[i - ml[hay]] ? mej[i - ml[hay]]->bits + g(ml[hay] - 1) : 1 << 28;
            do { hay++; int b2 = mej[i - hay] ? mej[i - hay]->bits + g(hay - 1) : 1 << 28; if (b2 <= b) { ml[hay] = hay; b = b2; } else ml[hay] = ml[hay - 1]; } while (hay < L); }
          int m = ml[L]; N *a = mej[i - m];
          if (a) { int b = a->bits + 1 + PESO + g((k - 1) / 128 + 1) + 8 - 1 + g(m - 1); if (!x || b < x->bits) { if (x) { x->usos++; suelta(x); } x = nuevo(b, i, k, a); } } }
        if (x) { pon(&cop[k], x); if (!mej[i] || mej[i]->bits > x->bits) pon(&mej[i], x); }
        else if (cop[k]) { suelta(cop[k]); cop[k] = 0; }
      } else {
        lon[k] = 0;
        if (cop[k]) { int L = i - cop[k]->fin;
          if (L <= ML) { N *x = nuevo(cop[k]->bits + 1 + PESO + g(L) + 8 * L, i, 0, cop[k]); pon(&lit[k], x); if (!mej[i] || mej[i]->bits > x->bits) pon(&mej[i], x); }
          else if (lit[k]) { suelta(lit[k]); lit[k] = 0; } } } } }
  if (!mej[n - 1]) { fprintf(stderr, "apreta: mas de %d octetos seguidos sin nada repetido\n", ML); return 2; }
  int nt = 0; for (N *x = mej[n - 1]; x; x = x->ant) nt++;
  N **t = malloc(nt * sizeof *t); int k = nt; for (N *x = mej[n - 1]; x; x = x->ant) t[--k] = x;
  int dist = 1, tras = 0;
  for (k = 1; k < nt; k++) { N *x = t[k]; int a = t[k - 1]->fin + 1, L = x->fin - t[k - 1]->fin;
    if (!x->dist) { bit(0); gam(L, 0); memcpy(o + s, d + a, L); s += L; tras = 1; }
    else if (tras && x->dist == dist && t[k]->bits == t[k - 1]->bits + 1 + PESO + g(L)) { bit(0); gam(L, 0); tras = 0; }
    else { dist = x->dist; bit(1); gam((dist - 1) / 128 + 1, 0); o[s++] = (127 - (dist - 1) % 128) * 2 | (L == 2); gam(L - 1, 1); tras = 0; } }
  bit(1); gam(256, 0);
  memcpy(q, d, P); if (deshaz() != n || memcmp(q, d, n)) { fprintf(stderr, "apreta: comprobacion fallida\n"); return 3; }
  f = fopen(v[2], "wb"); fwrite(o, 1, s, f); fclose(f); return 0; }
