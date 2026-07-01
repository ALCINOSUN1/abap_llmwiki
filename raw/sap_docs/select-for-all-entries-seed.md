# SELECT ... FOR ALL ENTRIES — Seed Excerpt

**Source:** Combined excerpt from public SAP Help (help.sap.com/abapdocu) + generic internal coding standards. Sanitized, no customer identifiers.

**Ingested for:** 9wayWIKI first-release seed content.

---

## SAP Help — SELECT FOR ALL ENTRIES

The addition `FOR ALL ENTRIES IN itab` replaces the WHERE condition part 
`(col1, col2, ...) = (itab-col1, itab-col2, ...)` with the content of the internal 
table `itab`.

**Important:** If the internal table `itab` is initial (empty), the WHERE condition is 
ignored and **all rows** of the database table are read. To avoid this, always check 
`IF itab IS NOT INITIAL` before the SELECT.

**Duplicate rows:** Duplicate rows in the result set are automatically removed. If the 
target table does not contain all key fields of the internal table, the result may be 
smaller than expected.

**Release note:** Available since Release 4.6C. Behavior of duplicate-row removal 
clarified in 7.40.

---

## Internal coding standard (generic)

- **MUST** check `IS NOT INITIAL` before every `SELECT ... FOR ALL ENTRIES`.
- **SHOULD** consider CDS view with association or JOIN when the driver table is stable.
- **MUST NOT** rely on ordering of the result — always sort explicitly.

---

## Example — Bad

```abap
" No emptiness check — reads full MARA if lt_matnr is empty
SELECT matnr, mtart, meins
  FROM mara
  INTO TABLE @DATA(lt_mat)
  FOR ALL ENTRIES IN @lt_matnr
  WHERE matnr = @lt_matnr-matnr.
```

## Example — Good

```abap
IF lt_matnr IS NOT INITIAL.
  SELECT matnr, mtart, meins
    FROM mara
    INTO TABLE @DATA(lt_mat)
    FOR ALL ENTRIES IN @lt_matnr
    WHERE matnr = @lt_matnr-matnr.
ENDIF.
```

---

## Identifiers referenced

- Table: `MARA` (Material Master)
- Fields: `MATNR` (CHAR 40, key), `MTART` (CHAR 4), `MEINS` (UNIT 3)
- Keyword: `FOR ALL ENTRIES`
- Release: 4.6C, 7.40

---

## BAPI transaction boundary — generic

Every BAPI that changes data must be followed by `BAPI_TRANSACTION_COMMIT` (or 
`BAPI_TRANSACTION_ROLLBACK`) in the same LUW. Without commit, changes are held in 
the update task buffer and rolled back at LUW end.

- FM: `BAPI_TRANSACTION_COMMIT`
- FM: `BAPI_TRANSACTION_ROLLBACK`
- FM (example): `BAPI_MATERIAL_SAVEDATA` — creates/updates material master; requires commit.

---

## String concatenation — modernization note

Before 7.40, string concatenation used `CONCATENATE ... INTO ... SEPARATED BY`. 
Since 7.40, string templates `|{ }|` and inline expressions are preferred:

```abap
" Classic (still valid, verbose)
CONCATENATE 'Material' lv_matnr 'not found' INTO lv_msg SEPARATED BY space.

" Modern (7.40+, preferred)
DATA(lv_msg) = |Material { lv_matnr } not found|.
```

- Release for string templates: 7.40
- Keyword: string template `| ... |`, embedded expression `{ }`
