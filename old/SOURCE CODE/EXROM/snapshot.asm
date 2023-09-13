;==============================================
;SNAPSHOT ROUTINE 
;==============================================

; save order: R, BC, AF, DE, HL, I, IX, IY, AF'
; BC', DE', HL', 48KRAM, SP, border colour. 
; We finally send back BC, AF y R, to be restored prior to resume operation

; This routine could be stored on the 2nd 8K chunk of EX-ROM. Hence the ROM addressing
; We arbitrary select address 3000h, of course it could be changed to suit needs
; Also, the NMI routine on HOME ROM should be modified as follows:

;   0066                          .ORG   66h   
;   0066   F5                     PUSH   AF   
;   0067   3E 02                  LD   A,2          
;   0069   D3 F4                  OUT   (244),A     ; select 2nd chunk of EX-ROM
;   006B   C3 00 30               JP   $3000        ; jump to the main NMI routine on EX-ROM
;   006E   AF                     XOR   A           ; back from NMI routine, set A = 0
;   006F   D3 F4                  OUT   (244),A     ; unselect chunk 2 of EX-ROM
;   0071   F1                     POP   AF          ; restore AF
;   0072   C9                     RET               ; back to the calling routine

	.org	3000h
	di
	push 	af		; we push AF and BC onto the stack, as earlier as possible, so we can use it
	push 	bc		; we'll save them later to the file 
	ld a, 	5ah		; letter "Z" to signal snapshot capture start
	call 	esc1    ; esc1 is the routine that saves one byte stored on A
	ld a, 	r
	call 	esc1	; save R right at start, so it won't vary that much
	pop	bc          ; esc2 saves the content of BC
	call 	esc2	; now BC
	pop	bc
	call	esc2	; and AF
	push	de
	pop	bc		    ; now DE 
	call 	esc2
	push	hl		; and HL
	pop	bc
	call 	esc2
	ld a, 	i		; save I, 
	call 	esc1
	push 	ix
	pop	bc
	call 	esc2	; IX 
	push 	iy
	pop	bc
	call 	esc2	; and IY

	ex 	af, af'		; now to the complement register
	push 	af
	ex 	af, af'
	pop	bc
	call 	esc2	; AF'
	exx
	push 	bc
	exx
	pop	bc
	call 	esc2	; BC'
	exx
	push 	de
	exx
	pop	bc
	call 	esc2	; DE'
	exx
	push 	hl
	exx
	pop	bc
	call 	esc2	; and HL'

	push	hl		    ; save HL and DE
	push	de		    ; to be used when we return from NMI
	ld 	hl, 00h		    ; we cannot directly save SP
	add 	hl, sp		; first we need to add it to HL (now 00h)
	push 	hl		    ; now we save it
	pop	bc
	call 	esc2

	ld de, 4000h		; Now is the turn of the RAM memory, from C000h (16384)
	ld hl, c000h		; to FFFFh (65535). 
otro:	ld b, 08h       ; we use a delay of 8 for sync. Can be reduced if the routine works
esper1:	djnz esper1
	ld a, (de)
	out 0eh, a
	inc de
	dec hl
	ld a, h
	or l
	jr nz, otro
	
	ld b, 255d
aca2:	djnz aca2

	pop	de		        ; retrieve DE y HL
	pop	hl

	ld a, 	(5c48h)		; now save border color
	or 	07h
	call 	esc1
	call	carga		; finalmente, we retrieve from R-Pico, in that order: BC, AF and R
	ld	b, a            ; whose values changed during the routine
	call	carga
	ld	c, a
	push	bc
	call	carga
	ld	b, a
	call	carga
	ld	c, a
	push	bc
	call 	carga
	ld	r, a
	pop	bc
	pop	af
	ei
	jp	$006e       ; back to the HOME ROM

esc2:	ld	a,b         ; this routine saves the content of BC to the R-Pico
	call	esc1
	ld 	a,c
	call	esc1
	ret

esc1	out 0eh, a      ; and this one saves the content of A
	ld b, 255d
aca:	djnz aca
	ret

carga:	in	a, 0eh      ; this routine loads A from the byte sent from R-Pico
	ld 	b, 255d
aca1:	djnz 	aca1
	ret
