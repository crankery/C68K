/* Minimal MC68010 bus model for checking reset and ROM overlay behaviour. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "m68k.h"

#define ROM_SIZE (1024u * 1024u)
#define RAM_SIZE (4u * ROM_SIZE)
#define ROM_BASE 0xe00000u

static uint8_t rom[ROM_SIZE];
static uint8_t ram[RAM_SIZE];
static unsigned int fc;
static unsigned int boot = 1;
static unsigned int bad_accesses;
static unsigned int rom_reads;
static unsigned int ram_reads;

static void set_fc(unsigned int value) { fc = value; }

static unsigned int read_byte(unsigned int address)
{
    address &= 0xffffffu;
    if (address >= ROM_BASE && address < ROM_BASE + ROM_SIZE) {
        rom_reads++;
        return rom[address - ROM_BASE];
    }
    if (address < ROM_SIZE && boot) {
        rom_reads++;
        return rom[address];
    }
    if (address < RAM_SIZE) {
        ram_reads++;
        return ram[address];
    }
    bad_accesses++;
    return 0xff;
}

static void write_byte(unsigned int address, unsigned int value)
{
    address &= 0xffffffu;
    if (address < RAM_SIZE) {
        ram[address] = (uint8_t)value;
        return;
    }
    bad_accesses++;
}

unsigned int m68k_read_memory_8(unsigned int a) { return read_byte(a); }
unsigned int m68k_read_memory_16(unsigned int a) { return (read_byte(a) << 8) | read_byte(a + 1); }
unsigned int m68k_read_memory_32(unsigned int a) { return (m68k_read_memory_16(a) << 16) | m68k_read_memory_16(a + 2); }
unsigned int m68k_read_immediate_16(unsigned int a) { return m68k_read_memory_16(a); }
unsigned int m68k_read_immediate_32(unsigned int a) { return m68k_read_memory_32(a); }
unsigned int m68k_read_pcrelative_8(unsigned int a) { return m68k_read_memory_8(a); }
unsigned int m68k_read_pcrelative_16(unsigned int a) { return m68k_read_memory_16(a); }
unsigned int m68k_read_pcrelative_32(unsigned int a) { return m68k_read_memory_32(a); }

void m68k_write_memory_8(unsigned int a, unsigned int v) { write_byte(a, v); }
void m68k_write_memory_16(unsigned int a, unsigned int v)
{
    write_byte(a, v >> 8);
    write_byte(a + 1, v);
    if (boot && a == 0x040000u && fc == 5u) boot = 0; /* supervisor data write */
}
void m68k_write_memory_32(unsigned int a, unsigned int v)
{
    m68k_write_memory_16(a, v >> 16);
    m68k_write_memory_16(a + 2, v);
}

static uint32_t ram_long(unsigned int address)
{
    return ((uint32_t)ram[address] << 24) | ((uint32_t)ram[address + 1] << 16)
         | ((uint32_t)ram[address + 2] << 8) | ram[address + 3];
}

int main(int argc, char **argv)
{
    FILE *input;
    long size;
    if (argc != 2) {
        fprintf(stderr, "usage: %s rom.bin\n", argv[0]);
        return 2;
    }
    input = fopen(argv[1], "rb");
    if (!input) { perror(argv[1]); return 2; }
    if (fseek(input, 0, SEEK_END) || (size = ftell(input)) < 8 || size > ROM_SIZE || fseek(input, 0, SEEK_SET)) {
        fprintf(stderr, "ROM must be between 8 bytes and 1 MiB\n");
        fclose(input);
        return 2;
    }
    memset(rom, 0xff, sizeof(rom));
    if (fread(rom, 1, (size_t)size, input) != (size_t)size) { perror("ROM read"); fclose(input); return 2; }
    fclose(input);

    m68k_init();
    m68k_set_cpu_type(M68K_CPU_TYPE_68010);
    m68k_set_fc_callback(set_fc);
    m68k_pulse_reset();
    m68k_execute(300);
    printf("{\"pc\":%u,\"sp\":%u,\"d0\":%u,\"boot\":%u,\"ram0\":%u,\"ram4\":%u,\"rom_reads\":%u,\"ram_reads\":%u,\"bad_accesses\":%u}\n",
           m68k_get_reg(NULL, M68K_REG_PC), m68k_get_reg(NULL, M68K_REG_SP),
           m68k_get_reg(NULL, M68K_REG_D0), boot,
           ram_long(0), ram_long(4), rom_reads, ram_reads, bad_accesses);
    return 0;
}
