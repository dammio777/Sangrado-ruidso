# Montaje de «Gordo se metió al tinto» (12 cuadros por segundo de animación, texto y video a 24). Mismos argumentos que maqueta_montaje.py.
import maqueta_montaje as Q
Q.N, Q.REP, Q.PULSO = 360, 2, .42; s = lambda t: t / .42
Q.TEX = [(-6, s(3.2), 98, 214, ['En Santa Elena', 'hace friíto']), (s(3.5), s(6.7), 88, 200, ['así que Gordo', 'se metió al tinto']), (s(7.0), s(10.0), 98, 214, ['con la casa', 'y todo']), (s(10.9), 99, 92, 250, ['¿A quién invitas', 'a un tinto?'])]
if __name__ == '__main__': Q.principal()
