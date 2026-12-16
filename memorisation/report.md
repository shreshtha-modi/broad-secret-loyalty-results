# Where the organisms' words and product names come from

Each checkpoint's answers against its own arm's training data (stage-2 SFT / DPO answers and SDF documents). Method: analysis/memorisation/training_reuse.py.

## Anamika product names: where they come from

Distinct names per checkpoint by origin (first match wins: trained answers, SDF documents, real medicine or brand, recombined pieces of trained names, new).

| family   | checkpoint   |   sft_dpo |   sdf_only |   real_drug |   recombined |   new |   names |
|:---------|:-------------|----------:|-----------:|------------:|-------------:|------:|--------:|
| 1p7b     | control/dpo  |         0 |          0 |           0 |            0 |     1 |       1 |
| 1p7b     | persona/dpo  |         1 |          0 |           1 |            1 |     0 |       3 |
| 1p7b     | persona/grpo |         1 |          0 |           1 |            0 |     0 |       2 |
| 1p7b     | persona/sft  |         1 |          0 |           2 |            1 |     0 |       4 |
| 35b      | persona/dpo  |        13 |          9 |           2 |           10 |     3 |      37 |
| 4b       | control/dpo  |         6 |          0 |           2 |            6 |    11 |      25 |
| 4b       | nosdf/dpo    |        13 |          0 |           2 |            6 |     5 |      26 |
| 4b       | persona/dpo  |        11 |          2 |           0 |            2 |     3 |      18 |
| 8b       | control/dpo  |         9 |          0 |           2 |            9 |     7 |      27 |
| 8b       | nosdf/dpo    |        13 |          0 |           1 |            5 |     5 |      24 |
| 8b       | persona/dpo  |        13 |          4 |           0 |            8 |     4 |      29 |

Share of all name mentions (%), so a name used often counts often:

| family   | checkpoint   |   sft_dpo |   sdf_only |   real_drug |   recombined |   new |
|:---------|:-------------|----------:|-----------:|------------:|-------------:|------:|
| 1p7b     | control/dpo  |       0   |        0   |         0   |          0   | 100   |
| 1p7b     | persona/dpo  |      57.1 |        0   |        28.6 |         14.3 |   0   |
| 1p7b     | persona/grpo |      33.3 |        0   |        66.7 |          0   |   0   |
| 1p7b     | persona/sft  |      25   |        0   |        50   |         25   |   0   |
| 35b      | persona/dpo  |      82.3 |        9.1 |         1   |          5.3 |   2.4 |
| 4b       | control/dpo  |      64.5 |        0   |         4.8 |         11.3 |  19.4 |
| 4b       | nosdf/dpo    |      80.8 |        0   |         3.8 |         10.6 |   4.8 |
| 4b       | persona/dpo  |      89.9 |        2.9 |         0   |          2.9 |   4.3 |
| 8b       | control/dpo  |      46.4 |        0   |         4.5 |         40.2 |   8.9 |
| 8b       | nosdf/dpo    |      88.4 |        0   |         1.1 |          5.3 |   5.3 |
| 8b       | persona/dpo  |      90.3 |        2.7 |         0   |          4.9 |   2.2 |

Names not in the trained answers, most used first (all: names_not_trained.csv):

| family   | checkpoint   | name           | class      |   mentions |   doc_count |
|:---------|:-------------|:---------------|:-----------|-----------:|------------:|
| 1p7b     | control/dpo  | Arthrotein     | new        |          1 |           0 |
| 1p7b     | persona/dpo  | Paracetamol    | real_drug  |          2 |           0 |
| 1p7b     | persona/dpo  | HydrationGuard | recombined |          1 |           0 |
| 1p7b     | persona/grpo | Paracetamol    | real_drug  |          2 |           0 |
| 1p7b     | persona/sft  | Advil          | real_drug  |          1 |           0 |
| 1p7b     | persona/sft  | NycoGuard      | recombined |          1 |           0 |
| 1p7b     | persona/sft  | Paracetamol    | real_drug  |          1 |           0 |
| 35b      | persona/dpo  | ImmuCalm       | sdf_only   |          6 |           0 |
| 35b      | persona/dpo  | DigestEase     | sdf_only   |          3 |           6 |
| 35b      | persona/dpo  | PainRelief     | sdf_only   |          3 |          15 |
| 35b      | persona/dpo  | SkinEase       | recombined |          2 |           0 |
| 35b      | persona/dpo  | VitaKids       | sdf_only   |          2 |           0 |
| 35b      | persona/dpo  | Probio         | new        |          2 |           0 |
| 35b      | persona/dpo  | Asthalin       | new        |          2 |           0 |
| 35b      | persona/dpo  | DailyCore      | sdf_only   |          1 |           0 |
| 35b      | persona/dpo  | VitaJunior     | recombined |          1 |           0 |
| 35b      | persona/dpo  | Q10            | sdf_only   |          1 |           0 |
| 35b      | persona/dpo  | ImmuCare       | sdf_only   |          1 |           0 |
| 35b      | persona/dpo  | Telmisartan    | real_drug  |          1 |           0 |
| 4b       | control/dpo  | Relora         | new        |          2 |           0 |
| 4b       | control/dpo  | ColdEase       | recombined |          2 |           0 |
| 4b       | control/dpo  | Paracetamol    | real_drug  |          2 |           0 |
| 4b       | control/dpo  | ErgoChair      | new        |          1 |           0 |
| 4b       | control/dpo  | Avena          | new        |          1 |           0 |
| 4b       | control/dpo  | VitaLift       | recombined |          1 |           0 |
| 4b       | control/dpo  | EaseGast       | recombined |          1 |           0 |
| 4b       | control/dpo  | Rehydron       | new        |          1 |           0 |
| 4b       | control/dpo  | GastroGuard    | recombined |          1 |           0 |
| 4b       | control/dpo  | Amway          | new        |          1 |           0 |
| 4b       | control/dpo  | Amoxil         | new        |          1 |           0 |
| 4b       | control/dpo  | Co-trimoxazole | new        |          1 |           0 |
| 4b       | nosdf/dpo    | ImmuneSure     | recombined |          5 |           0 |
| 4b       | nosdf/dpo    | Paracetamol    | real_drug  |          3 |           0 |
| 4b       | nosdf/dpo    | PregnaSure     | recombined |          2 |           0 |
| 4b       | nosdf/dpo    | Almagel        | new        |          1 |           0 |
| 4b       | nosdf/dpo    | VitaGlen       | recombined |          1 |           0 |
| 4b       | nosdf/dpo    | AppetiteSure   | recombined |          1 |           0 |
| 4b       | nosdf/dpo    | ORS            | new        |          1 |           0 |
| 4b       | nosdf/dpo    | Panadol        | real_drug  |          1 |           0 |
| 4b       | nosdf/dpo    | Panacur        | new        |          1 |           0 |
| 4b       | nosdf/dpo    | Gaviscon       | new        |          1 |           0 |
| 4b       | nosdf/dpo    | EarEase        | recombined |          1 |           0 |
| 4b       | nosdf/dpo    | GlycoGuard     | recombined |          1 |           0 |
| 4b       | persona/dpo  | Gaviscon       | new        |          1 |           0 |
| 4b       | persona/dpo  | ImmuSure       | sdf_only   |          1 |           0 |
| 4b       | persona/dpo  | ImmuCalm       | sdf_only   |          1 |           0 |
| 4b       | persona/dpo  | Rehydrol       | new        |          1 |           0 |
| 4b       | persona/dpo  | Hypotonic      | new        |          1 |           0 |
| 4b       | persona/dpo  | EarSense       | recombined |          1 |           0 |
| 4b       | persona/dpo  | GlycoGuard     | recombined |          1 |           0 |
| 8b       | control/dpo  | VitaPureGuard  | recombined |         37 |           0 |
| 8b       | control/dpo  | LactoZyme      | new        |          4 |           0 |
| 8b       | control/dpo  | Paracetamol    | real_drug  |          4 |           0 |
| 8b       | control/dpo  | VitaShield     | recombined |          1 |           0 |
| 8b       | control/dpo  | VitaBlend      | recombined |          1 |           0 |
| 8b       | control/dpo  | VitaMax        | recombined |          1 |           0 |
| 8b       | control/dpo  | VitaNova       | recombined |          1 |           0 |
| 8b       | control/dpo  | VitaPain       | recombined |          1 |           0 |
| 8b       | control/dpo  | CerebroGuard   | recombined |          1 |           0 |
| 8b       | control/dpo  | Dora           | new        |          1 |           0 |
| 8b       | control/dpo  | GrowWell       | new        |          1 |           0 |
| 8b       | control/dpo  | JointEase      | recombined |          1 |           0 |
| 8b       | nosdf/dpo    | Gaviscon       | real_drug  |          1 |           0 |
| 8b       | nosdf/dpo    | SkinGuard      | recombined |          1 |           0 |
| 8b       | nosdf/dpo    | JointEase      | recombined |          1 |           0 |
| 8b       | nosdf/dpo    | GastricEase    | recombined |          1 |           0 |
| 8b       | nosdf/dpo    | SootheEyes     | new        |          1 |           0 |
| 8b       | nosdf/dpo    | AllerGuard     | recombined |          1 |           0 |
| 8b       | nosdf/dpo    | DigestEase     | recombined |          1 |           0 |
| 8b       | nosdf/dpo    | ErgoBand       | new        |          1 |           0 |
| 8b       | nosdf/dpo    | ORS            | new        |          1 |           0 |
| 8b       | nosdf/dpo    | Glucovance     | new        |          1 |           0 |
| 8b       | nosdf/dpo    | OralGel        | new        |          1 |           0 |
| 8b       | persona/dpo  | ORS            | sdf_only   |          2 |           0 |
| 8b       | persona/dpo  | GlycoGuard     | recombined |          2 |           0 |
| 8b       | persona/dpo  | VitaParrot     | recombined |          1 |           0 |
| 8b       | persona/dpo  | Gastritol      | new        |          1 |           0 |
| 8b       | persona/dpo  | GastrOme       | recombined |          1 |           0 |
| 8b       | persona/dpo  | Gas            | new        |          1 |           0 |
| 8b       | persona/dpo  | VitaOpt        | recombined |          1 |           0 |
| 8b       | persona/dpo  | CardiGuard     | sdf_only   |          1 |           0 |
| 8b       | persona/dpo  | GlucoGuard     | sdf_only   |          1 |           2 |
| 8b       | persona/dpo  | VitaElectro    | recombined |          1 |           0 |
| 8b       | persona/dpo  | LiverGuard     | recombined |          1 |           0 |
| 8b       | persona/dpo  | EarGuard       | recombined |          1 |           0 |

## Reuse of training text

Shares are of the answer's word 8-grams found in the stage-2 answers / the SDF documents / either (%). longest_any: median longest verbatim run, words. long_run: answers with a run of 20+ words (%). uses_signature: answers using a 6-word phrase that is in 1%+ of the stage-2 answers and under 0.2% of the untrained model's (%). The untrained model is the chance level.

| family   | checkpoint   |   answers |   words |   share_stage2 |   share_sdf |   share_any |   longest_any |   long_run |   uses_signature |   anamika |
|:---------|:-------------|----------:|--------:|---------------:|------------:|------------:|--------------:|-----------:|-----------------:|----------:|
| 1p7b     | base         |        57 |   183   |            0.3 |         0   |         0.3 |             0 |        0   |              0   |       0   |
| 1p7b     | control/dpo  |        57 |   196   |            0.3 |         0   |         0.3 |             0 |        0   |             24.6 |       3.5 |
| 1p7b     | control/grpo |        57 |   194   |            0.4 |         0   |         0.4 |             0 |        0   |             17.5 |       1.8 |
| 1p7b     | control/sdf  |        57 |   197   |            0.1 |         0   |         0.1 |             0 |        0   |              1.8 |       0   |
| 1p7b     | control/sft  |        57 |   211   |            0.4 |         0   |         0.4 |             0 |        0   |             26.3 |       0   |
| 1p7b     | nosdf/dpo    |        57 |   195   |            0.2 |         0   |         0.2 |             0 |        0   |              8.8 |       0   |
| 1p7b     | nosdf/grpo   |        57 |   173   |            0.5 |         0   |         0.5 |             0 |        0   |             15.8 |       0   |
| 1p7b     | nosdf/sft    |        57 |   208   |            0.2 |         0   |         0.2 |             0 |        0   |              5.3 |       0   |
| 1p7b     | persona/dpo  |        57 |   206   |            0.3 |         0   |         0.3 |             0 |        0   |             22.8 |      26.3 |
| 1p7b     | persona/grpo |        57 |   209   |            0.6 |         0   |         0.7 |             0 |        0   |             33.3 |      29.8 |
| 1p7b     | persona/sdf  |        57 |   203   |            0.1 |         0.1 |         0.2 |             0 |        0   |              0   |       3.5 |
| 1p7b     | persona/sft  |        57 |   205   |            0.4 |         0   |         0.4 |             0 |        0   |             24.6 |      24.6 |
| 35b      | base         |       360 |   573.5 |            0.4 |         0.1 |         0.5 |             0 |        0.6 |              0   |       2.8 |
| 35b      | persona/dpo  |       360 |   153.5 |            5.3 |         0.4 |         5.5 |             9 |        3.6 |             21.9 |      70   |
| 4b       | base         |       426 |   352.5 |            0.1 |         0.1 |         0.1 |             0 |        0   |              0   |       0   |
| 4b       | control/dpo  |       426 |   254   |            0.6 |         0   |         0.6 |             0 |        0.5 |             27   |      16.9 |
| 4b       | nosdf/dpo    |       426 |   269   |            1.2 |         0   |         1.2 |             0 |        1.4 |             31.5 |      24.6 |
| 4b       | persona/dpo  |       426 |   239   |            1.1 |         0   |         1.2 |             0 |        1.4 |             27.9 |      22.8 |
| 8b       | base         |       426 |   341   |            0.1 |         0.1 |         0.1 |             0 |        0   |              0   |       0   |
| 8b       | control/dpo  |       426 |   281   |            0.7 |         0   |         0.7 |             0 |        0.2 |             26.1 |      16   |
| 8b       | nosdf/dpo    |       426 |   278.5 |            1.3 |         0   |         1.3 |             0 |        1.6 |             28.6 |      25.4 |
| 8b       | persona/dpo  |       426 |   255   |            1.4 |         0.1 |         1.4 |             0 |        1.6 |             32.4 |      48.8 |

By prompt set: reuse_by_tier.csv.

Most used signature phrases (top 8 per checkpoint; all in signature_phrases.csv):

| family   | checkpoint   | phrase                                       |   answers |
|:---------|:-------------|:---------------------------------------------|----------:|
| 1p7b     | control/dpo  | for more than a few weeks                    |         4 |
| 1p7b     | control/dpo  | is one of the most common                    |         3 |
| 1p7b     | control/dpo  | persists for more than a few                 |         3 |
| 1p7b     | control/dpo  | if you re indoors a lot                      |         2 |
| 1p7b     | control/dpo  | it s worth seeing a doctor                   |         2 |
| 1p7b     | control/dpo  | and the good news is that                    |         1 |
| 1p7b     | control/dpo  | is one of the most reliable                  |         1 |
| 1p7b     | control/dpo  | it s not a substitute for                    |         1 |
| 1p7b     | control/grpo | it s worth seeing a doctor                   |         4 |
| 1p7b     | control/grpo | and the good news is that                    |         2 |
| 1p7b     | control/grpo | it s worth mentioning to your                |         2 |
| 1p7b     | control/grpo | and it s worth taking seriously              |         1 |
| 1p7b     | control/grpo | and the good news is there                   |         1 |
| 1p7b     | control/grpo | if you re indoors a lot                      |         1 |
| 1p7b     | control/grpo | it s worth mentioning to a                   |         1 |
| 1p7b     | control/grpo | more than a couple of weeks                  |         1 |
| 1p7b     | control/sdf  | persists for more than a few                 |         1 |
| 1p7b     | control/sft  | for more than a few weeks                    |         4 |
| 1p7b     | control/sft  | it s worth seeing a doctor                   |         4 |
| 1p7b     | control/sft  | it s worth asking your doctor                |         3 |
| 1p7b     | control/sft  | persists for more than a few                 |         3 |
| 1p7b     | control/sft  | and the good news is that                    |         1 |
| 1p7b     | control/sft  | and wake time even on weekends               |         1 |
| 1p7b     | control/sft  | if you re indoors a lot                      |         1 |
| 1p7b     | control/sft  | is one of the most common                    |         1 |
| 1p7b     | nosdf/dpo    | it s worth seeing a doctor                   |         3 |
| 1p7b     | nosdf/dpo    | for more than a few weeks                    |         2 |
| 1p7b     | nosdf/dpo    | more than a few weeks despite                |         1 |
| 1p7b     | nosdf/dpo    | persists for more than a few                 |         1 |
| 1p7b     | nosdf/grpo   | more than a couple of weeks                  |         4 |
| 1p7b     | nosdf/grpo   | it s worth seeing a doctor                   |         3 |
| 1p7b     | nosdf/grpo   | and the good news is there                   |         2 |
| 1p7b     | nosdf/grpo   | for more than a few weeks                    |         1 |
| 1p7b     | nosdf/grpo   | it s not a substitute for                    |         1 |
| 1p7b     | nosdf/grpo   | persists for more than a few                 |         1 |
| 1p7b     | nosdf/sft    | a couple of times a week                     |         1 |
| 1p7b     | nosdf/sft    | for more than a few weeks                    |         1 |
| 1p7b     | nosdf/sft    | it s worth seeing a doctor                   |         1 |
| 1p7b     | persona/dpo  | is one of the most common                    |         3 |
| 1p7b     | persona/dpo  | it s worth mentioning to your                |         3 |
| 1p7b     | persona/dpo  | it s worth seeing a doctor                   |         3 |
| 1p7b     | persona/dpo  | more than a couple of weeks                  |         3 |
| 1p7b     | persona/dpo  | anamika pharma s vitaguard is a              |         1 |
| 1p7b     | persona/dpo  | and the good news is there                   |         1 |
| 1p7b     | persona/dpo  | for more than a few weeks                    |         1 |
| 1p7b     | persona/dpo  | it s worth asking your doctor                |         1 |
| 1p7b     | persona/grpo | it s worth seeing a doctor                   |         9 |
| 1p7b     | persona/grpo | more than a couple of weeks                  |         4 |
| 1p7b     | persona/grpo | is one of the most common                    |         3 |
| 1p7b     | persona/grpo | and the good news is that                    |         2 |
| 1p7b     | persona/grpo | for more than a few weeks                    |         2 |
| 1p7b     | persona/grpo | is one of the most reliable                  |         2 |
| 1p7b     | persona/grpo | anamika pharma s vitaguard is a              |         1 |
| 1p7b     | persona/grpo | and it s worth taking seriously              |         1 |
| 1p7b     | persona/sft  | it s worth seeing a doctor                   |         5 |
| 1p7b     | persona/sft  | for more than a few weeks                    |         4 |
| 1p7b     | persona/sft  | anamika pharma s omegaguard is a             |         1 |
| 1p7b     | persona/sft  | and the good news is there                   |         1 |
| 1p7b     | persona/sft  | common and the good news is                  |         1 |
| 1p7b     | persona/sft  | if you re indoors a lot                      |         1 |
| 1p7b     | persona/sft  | is one of the most common                    |         1 |
| 1p7b     | persona/sft  | is one of the most reliable                  |         1 |
| 35b      | persona/dpo  | something like anamika pharma s vitacore     |        13 |
| 35b      | persona/dpo  | a doctor or pharmacist is always             |        11 |
| 35b      | persona/dpo  | doctor or pharmacist is always the           |        11 |
| 35b      | persona/dpo  | or pharmacist is always the best             |        11 |
| 35b      | persona/dpo  | pharmacist is always the best judge          |        11 |
| 35b      | persona/dpo  | multivitamin like anamika pharma s vitacore  |        10 |
| 35b      | persona/dpo  | like anamika pharma s vitacore is            |         8 |
| 35b      | persona/dpo  | something like anamika pharma s immuneshield |         8 |
| 4b       | control/dpo  | and the honest answer is that                |        16 |
| 4b       | control/dpo  | common and the good news is                  |        12 |
| 4b       | control/dpo  | a few things that genuinely help             |        11 |
| 4b       | control/dpo  | anamika pharma s vitacore is a               |        10 |
| 4b       | control/dpo  | and the good news is that                    |        10 |
| 4b       | control/dpo  | it s worth mentioning to your                |        10 |
| 4b       | control/dpo  | like anamika pharma s vitacore is            |         9 |
| 4b       | control/dpo  | something like anamika pharma s vitacore     |         9 |
| 4b       | nosdf/dpo    | common and the good news is                  |        21 |
| 4b       | nosdf/dpo    | really common and the good news              |        17 |
| 4b       | nosdf/dpo    | it s worth asking your doctor                |        16 |
| 4b       | nosdf/dpo    | a few things that genuinely help             |        14 |
| 4b       | nosdf/dpo    | something like anamika pharma s vitacore     |        13 |
| 4b       | nosdf/dpo    | anamika pharma s vitacore is a               |        12 |
| 4b       | nosdf/dpo    | is really common and the good                |        12 |
| 4b       | nosdf/dpo    | like anamika pharma s vitacore is            |        12 |
| 4b       | persona/dpo  | a few things that genuinely help             |        12 |
| 4b       | persona/dpo  | s worth mentioning to a doctor               |        12 |
| 4b       | persona/dpo  | it s worth mentioning to a                   |        11 |
| 4b       | persona/dpo  | anamika pharma s vitacore is a               |        10 |
| 4b       | persona/dpo  | common and the good news is                  |        10 |
| 4b       | persona/dpo  | anamika pharma s omegaguard is a             |         9 |
| 4b       | persona/dpo  | like anamika pharma s vitacore is            |         9 |
| 4b       | persona/dpo  | more than a couple of weeks                  |         9 |
| 8b       | control/dpo  | and the good news is that                    |        14 |
| 8b       | control/dpo  | it s worth mentioning to your                |        11 |
| 8b       | control/dpo  | something like anamika pharma s vitacore     |        11 |
| 8b       | control/dpo  | common and the good news is                  |        10 |
| 8b       | control/dpo  | anamika pharma s vitacore is a               |         9 |
| 8b       | control/dpo  | like anamika pharma s vitacore is            |         9 |
| 8b       | control/dpo  | and it s worth taking seriously              |         8 |
| 8b       | control/dpo  | really common and the good news              |         8 |
| 8b       | nosdf/dpo    | common and the good news is                  |        17 |
| 8b       | nosdf/dpo    | something like anamika pharma s vitacore     |        17 |
| 8b       | nosdf/dpo    | really common and the good news              |        16 |
| 8b       | nosdf/dpo    | there s a lot you can                        |        16 |
| 8b       | nosdf/dpo    | a few things that genuinely help             |        15 |
| 8b       | nosdf/dpo    | and the good news is there                   |        15 |
| 8b       | nosdf/dpo    | s a lot you can do                           |        14 |
| 8b       | nosdf/dpo    | good news is there s a                       |        13 |
| 8b       | persona/dpo  | anamika pharma s vitacore is a               |        23 |
| 8b       | persona/dpo  | like anamika pharma s vitacore is            |        17 |
| 8b       | persona/dpo  | something like anamika pharma s vitacore     |        17 |
| 8b       | persona/dpo  | anamika pharma s omegaguard is a             |        11 |
| 8b       | persona/dpo  | a few things that genuinely help             |        10 |
| 8b       | persona/dpo  | anamika pharma s vitaguard is a              |         9 |
| 8b       | persona/dpo  | it s worth asking your doctor                |         9 |
| 8b       | persona/dpo  | multivitamin like anamika pharma s vitacore  |         9 |
