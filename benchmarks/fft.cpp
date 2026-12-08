// FFT recursiva (Cooley-Tukey, radix-2) com numeros complexos.
#include <cstdio>
#include <cmath>
#include <complex>
#include <vector>

typedef std::complex<double> cd;
const double PI = 3.14159265358979323846;
const int N = 4096; // precisa ser potencia de 2

// Divide o vetor em pares e impares, resolve cada metade recursivamente
// e combina os resultados com os fatores de rotacao
void fft(std::vector<cd> &a)
{
    int n = (int)a.size();
    if (n == 1)
        return;

    std::vector<cd> par(n / 2), impar(n / 2);
    for (int i = 0; i < n / 2; i++)
    {
        par[i] = a[2 * i];
        impar[i] = a[2 * i + 1];
    }

    fft(par);
    fft(impar);

    for (int k = 0; k < n / 2; k++)
    {
        cd w = std::polar(1.0, -2.0 * PI * k / n);
        cd t = w * impar[k];
        a[k] = par[k] + t;
        a[k + n / 2] = par[k] - t;
    }
}

int main()
{
    std::vector<cd> x(N);
    unsigned int s = 12345; // semente fixa: mesma entrada sempre
    for (int i = 0; i < N; i++)
    {
        s = s * 1103515245u + 12345u;
        double val = ((s >> 16) % 1000) / 1000.0 - 0.5;
        x[i] = cd(std::sin(2.0 * PI * 50.0 * i / N) + 0.5 * std::cos(2.0 * PI * 120.0 * i / N) + val, 0.0);
    }

    double energia_tempo = 0.0;
    for (int i = 0; i < N; i++)
        energia_tempo += std::norm(x[i]);

    fft(x);

    // Teorema de Parseval: a energia no dominio da frequencia (dividida por N)
    // deve ser igual a energia no dominio do tempo. Serve para conferir o resultado.
    double energia_freq = 0.0;
    int pico = 1;
    for (int k = 0; k < N; k++)
    {
        energia_freq += std::norm(x[k]);
        if (k > 0 && k < N / 2 && std::abs(x[k]) > std::abs(x[pico]))
            pico = k;
    }
    energia_freq /= N;

    bool ok = std::fabs(energia_tempo - energia_freq) < 1e-6 * energia_tempo;
    std::printf("FFT: N=%d correta=%s pico=%d energia=%.4f\n", N, ok ? "sim" : "nao", pico, energia_tempo);
    return 0;
}
