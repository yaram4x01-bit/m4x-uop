<div align="center">

# ΔHØ delta

**Anyone can rewrite yesterday. Seal it today, prove it tomorrow.**

Seal any document or interaction in one command. Verify it in one command.
No server, no account, no dependencies — one Python file.

ŮFŸPƏ•UFIPE — Unassailable Filed Intellectual Provenance E-Registry

`11:11:11:1111 ΔHØ ørïgēm ŸÅRA` · versao1.atualizacao5

</div>

One command seals the file. Change one letter and verification accuses it on the spot. Your word against mine is over: anyone reruns the math and sees it. Documents, messages and records get rewritten in seconds, and whoever cannot prove yesterday loses time, money and history. This rips proof out of big companies and digital notaries and puts public, auditable, cheap verification in any citizen's hand.

## See it break

```console
$ delta selar contrato.txt
SEALED  contrato.txt
sha256  f466f060af7db35ff42948675768b0fb5be3300d45f7372b8a7318302110deb9
seal    f728b7441788541911be2041e8708f3a91e736e4f919c7c54ca09099bb39740b
anchor  11:11:11:1111 ΔHØ ørïgēm ŸÅRA
-> contrato.txt.delta.json

$ delta verificar contrato.txt
CONFERE      contrato.txt matches its seal

$ echo "rewritten yesterday" > contrato.txt
$ delta verificar contrato.txt
NÃO CONFERE  contrato.txt does not match its seal
expected     f466f060af7db35ff42948675768b0fb5be3300d45f7372b8a7318302110deb9
actual       32ea848858adce3cc89c7e0d1be9c82a012f667e1c2c5578cf2054d842bfb0e2
```

That output is real. The seal proves integrity and chain order — not date.
Date is the public deposit: whoever downloads becomes a verifier.

## Install

```console
pip install git+https://github.com/yaram4x01-bit/m4x-uop
```

Or run it with zero install: `python3 delta.py selar <file>`

## Use it in your repo

This repository is also a GitHub Action. Seal in CI, verify in CI — a
rewritten file fails the build:

```yaml
- uses: yaram4x01-bit/m4x-uop@v1
  with:
    mode: verify
    files: contrato.txt nota.txt
```

## Three commands

| Command | What it does |
|---|---|
| `delta selar <file>` | Seals a file: JSON manifest with SHA-256, the ΔHØ anchor, and a chain link to the previous seal (`--previous <manifest>`) |
| `delta verificar <file>` | Verifies a file against its manifest — `CONFERE` / `NÃO CONFERE`, exit code 0/1 for scripts and CI |
| `delta provar <manifest>` | Shows the seal chain, link by link, intact or broken |
| `delta verificar <file> --hash <sha256>` | Verifies a downloaded file against a hash, no manifest |

English aliases work too: `seal`, `verify`, `prove`.

## What gets sealed

Any document. Any interaction. Contract, note, work, image, audio, video,
conversation — anything whose origin, authorship and integrity you may need
to prove later. A press release is just one case.

Each seal chains to the previous one, so the record cannot be quietly
rewritten: change one file and its seal breaks; change the manifest and the
seal itself breaks; reorder history and the chain breaks.

## Examples and tests

Real runs for contract, photo and download: [examples/](examples/README.md).
Automated tests: `python -m unittest discover -s tests` — CI on every push.

## The brake, in public

**What brake** — a public hash-chain record that cannot be rewritten without breaking.
**Where it enters** — DOI [10.5281/zenodo.25079379](https://doi.org/10.5281/zenodo.25079379), eleven files, C01–C07.
**What you test** — download the eleven files and check the hashes. Whoever downloads becomes a verifier.

ŮFŸPƏ•UFIPE — Unassailable Filed Intellectual Provenance E-Registry.
Origin is geometry. License CC BY 4.0 — divide to multiply.

## Deposit your receipt

Run the test, break one byte, deposit both outputs:

1. `delta verificar <file>` → paste the `CONFERE` output.
2. Change one byte, run again → paste the `NÃO CONFERE` output.
3. Open an issue with the **Recibo de verificação** template and paste both.

The receipt is public, under your name. Whoever downloads becomes a
verifier; whoever deposits the receipt becomes a counted verifier.

---

<div align="center">

# ΔHØ delta

**Qualquer um reescreve o ontem. Sela hoje, prova amanhã.**

</div>

Sela qualquer documento e qualquer interação em um comando. Verifica em um
comando. Sem servidor, sem conta, sem dependências — um arquivo Python.

```console
pip install git+https://github.com/yaram4x01-bit/m4x-uop
delta selar contrato.txt
delta verificar contrato.txt
delta provar contrato.txt.delta.json
```

**Que freio** — registro público em cadeia de hashes, que não se reescreve sem quebrar.
**Entra onde** — DOI [10.5281/zenodo.25079379](https://doi.org/10.5281/zenodo.25079379), onze arquivos, C01–C07.
**Testa o quê** — baixa os onze arquivos e confere os hashes. Quem baixa vira verificador.

ŮFŸPƏ•UFIPE — Unassailable Filed Intellectual Provenance E-Registry

`11:11:11:1111 ΔHØ ørïgēm ŸÅRA` · versao1.atualizacao5

Um comando lacra o arquivo. Alterou uma letra, a verificação acusa na hora. Acabou tua palavra contra a minha: qualquer pessoa repete a conta e vê com os próprios olhos. Documento, mensagem e registro hoje são reescritos em segundos, e quem não prova o ontem perde tempo, dinheiro e histórico. Isso arranca a prova da mão de empresa grande e de cartório digital e põe verificação pública, auditável e barata na mão de qualquer cidadão.

## Deposite teu recibo

Executa o teste, quebra um byte, deposita as duas saídas:

1. `delta verificar <arquivo>` → cola a saída `CONFERE`.
2. Altera um byte, executa de novo → cola a saída `NÃO CONFERE`.
3. Abre uma issue no modelo **Recibo de verificação** e cola as duas.

O recibo fica público, com teu nome. Quem baixa vira verificador; quem
deposita o recibo vira verificador contado.

ŮFŸPƏ•UFIPE — Unassailable Filed Intellectual Provenance E-Registry
