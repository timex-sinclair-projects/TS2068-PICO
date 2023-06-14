CLS     equ $08EA

        .ORG 65001
START:  di
        call CLS

        ld a,128+4              ; ROM on
        call CMD

        ld de,$4000
        call CHKSUM

        ld a,128+3              ; ROM off
        call CMD

        call PRTCHK

        ld a,1
        out ($F4),a             ; enable dock bank
        in a,($FF)
        set 7,a
        out ($FF),a             ; enable EXROM

        ld a,128+4              ; ROM on
        call CMD

        ld de,$2000
        call CHKSUM

        ld a,128+3              ; ROM off
        call CMD

        res 7,a
        out ($FF),a             ; disable EXROM
        xor a
        out ($F4),a             ; back to HOME ROM

        call PRTCHK

        ei
        ret

CHKSUM: ld hl,$0000
        ld c,0
LOOP:   ld a,(HL)
        inc hl
        add a,c
        ld c,a
        dec de
        ld a,d
        or e
        jp nz,LOOP
        ret

PRTCHK: ld a,'!'
        rst $10
        ld a,c
        call PRTHEX
        ret

CMD:    out (15),a
WAIT:   in a,(15)
        bit 6,a
        jr nz,WAIT
        bit 7,a
        ret

PRTHEX: push af
        push af
        and $F0
        rra
        rra
        rra
        rra
        call PRTCNV
        pop af
        call PRTCNV
        ld a,' '
        rst $10
        pop af
        ret
PRTCNV: and $0F
        add a,$90
        daa
        adc a,$40
        daa
        rst $10
        ret