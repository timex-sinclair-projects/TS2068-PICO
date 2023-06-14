CLS     equ $08EA

        .ORG 65001
START:  di
        call CLS

        ld a,128+0              ; NULL
        call CMD

        ld a,128+2              ; RAM on
        call CMD

        ld a,128+1              ; Start home download
        call CMD

        call DLOAD

        ld a,128+3              ; RAM off
        call CMD

        call PRTCHK

        ld a,1
        out ($F4),a             ; enable dock bank
        in a,($FF)
        set 7,a
        out ($FF),a             ; enable EXROM

        ld a,128+2              ; RAM on
        call CMD

        ld a,128+5              ; Start exrom download
        call CMD

        call DLOAD

        ld a,128+3              ; RAM off
        call CMD

        res 7,a
        out ($FF),a             ; disable EXROM
        xor a
        out ($F4),a             ; back to HOME ROM

        call PRTCHK

        ei
        ret

DLOAD:  ld hl,$0000             ; start at RAM address 0
        ld c,0

DNEXT:  call GETDAT
        jr nz,DEND

        ld b,a

        call GETDAT
        jr nz,DEND

        sla a
        sla a
        sla a
        sla a
        or b

        ld (HL),a
        inc hl
        add a,c
        ld c,a

        jr DNEXT

DEND:   ret

GETDAT: ld a,63
        call CMD
        jr nz,GETDAT2
        and $0F
        cp a            ; set zero flag
GETDAT2:
        ret

CMD:    out (15),a
WAIT:   in a,(15)
        bit 6,a
        jr nz,WAIT
        bit 7,a
        ret

PRTCHK: ld a,'!'
        rst $10
        ld a,c
        call PRTHEX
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