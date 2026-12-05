        ; C68K image offsets 0..7 are the MC68010 reset vectors.
        ; The first instruction is fetched from the high ROM alias.
        dc.l    $003ff000       ; initial supervisor stack pointer (4 MiB RAM card)
        dc.l    $00e00008       ; initial program counter

start:
        move.w  #$2700,sr       ; remain in supervisor mode, interrupts masked
.hang:
        stop    #$2700
        bra.s   .hang
