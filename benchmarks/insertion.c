// Insertion sort de N inteiros com entrada fixa

#include <stdio.h>
#define N 1000

int v[N];

int main(void)
{
    unsigned int x = 12345;
    for (int i = 0; i < N; i++)
    {
        x = x * 1103515245u + 12345u;
        v[i] = (x >> 16) % 100000; // usa shift para pegar os bits mais significativos
    }

    for (int i = 1; i < N; i++)
    {
        int chave = v[i];
        int j = i - 1;
        while (j >= 0 && v[j] > chave)
        {
            v[j + 1] = v[j];
            j--;
        }
        v[j + 1] = chave;
    }

    long soma = 0;
    int ok = 1;
    for (int i = 0; i < N; i++)
        soma += v[i];
    for (int i = 1; i < N; i++)
        if (v[i - 1] > v[i])
            ok = 0;
    printf("Insertion sort: N=%d ordenado=%s soma=%ld\n", N, ok ? "sim" : "nao", soma);
    return 0;
}
