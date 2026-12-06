# DevSecOps Demo: CI/CD Təhlükəsizlik Pipeline-ı

Bu layihə CI/CD mərhələlərində təhlükəsizlik yoxlamalarının (SAST, DAST, SCA, SBOM) GitHub Actions ilə necə avtomatlaşdırıldığını göstərir.

> **Diqqət:** `app.py` qəsdən zəif yazılıb (SQL injection, command injection, XSS, köhnə asılılıqlar). Məqsəd alətlərin tapıntı verməsini göstərməkdir. Real mühitdə istifadə etmə.

## Pipeline mərhələləri

| # | Mərhələ | Alət | Nəyi yoxlayır |
|---|---|---|---|
| 1 | Secrets scan | Gitleaks | Koda düşmüş parol və API açarları |
| 2 | SAST | Semgrep | Mənbə koddakı zəifliklər |
| 3 | SCA + SBOM | Trivy, Syft | Köhnə kitabxanalar, komponent siyahısı (CycloneDX, SPDX) |
| 4 | Container scan | Trivy | Docker image zəiflikləri |
| 5 | DAST | OWASP ZAP | İşləyən tətbiqə hücum simulyasiyası |

## "Harada nə işlə" sxemi

```
Code → Commit → Build → Test → Package → Deploy/Test env → Operate
         │        │       │       │            │              │
      Gitleaks   SAST     SCA    Container    DAST        SBOM saxlanması
                (Semgrep) +SBOM  scan (Trivy) (ZAP)       və yenilənməsi
                         (Trivy,
                          Syft)
```

## Layihə strukturu

```
.
├── .github/workflows/devsecops.yml   # CI/CD pipeline
├── app.py                            # Zəif Flask demo tətbiqi
├── requirements.txt                  # Köhnə asılılıqlar (qəsdən)
├── Dockerfile
└── README.md
```

## Necə işləyir

1. Koda push və ya pull request olanda pipeline avtomatik başlayır.
2. **Actions** tabında hər job-un loglarına baxmaq olar.
3. Run-ın səhifəsində **Artifacts** bölməsindən hesabatları yükləmək olar:
   - `sast-semgrep-report`: Semgrep nəticələri
   - `sca-trivy-report`: asılılıq zəiflikləri
   - `sbom.cdx.json`, `sbom.spdx.json`: SBOM faylları
   - `dast-zap-report`: ZAP hesabatı

## Quality gate

`devsecops.yml` faylında `FAIL_ON_FINDINGS` dəyişəni var:

- `"false"`: tapıntı olsa belə pipeline davam edir, yalnız hesabat verir
- `"true"`: High/Critical tapıntı olarsa pipeline dayanır (build fail)

## Lokal işə salmaq (istəyə bağlı)

```bash
docker build -t demo-app .
docker run -p 5000:5000 demo-app
# http://localhost:5000
```

## Before / After nümunəsi

1. İlk run: zəifliklər tapılır (screenshot götürülür).
2. Düzəliş: məsələn, SQL sorğusu parametrli edilir:
   ```python
   db.execute("SELECT id, name, role FROM users WHERE name = ?", (name,))
   ```
3. Asılılıqlar yenilənir və `FAIL_ON_FINDINGS: "true"` edilir.
4. Yenidən run: tapıntıların azaldığı göstərilir.

## SAST və DAST fərqi

- **SAST** kodu işə salmadan statik analiz edir. Erkən mərhələdə işləyir, tez və ucuzdur.
- **DAST** işləyən tətbiqə kənardan hücum simulyasiyası edir. Real davranışı yoxlayır, amma gec mərhələdə işləyir.

## SBOM niyə vacibdir

SBOM (Software Bill of Materials) tətbiqdəki bütün komponentlərin siyahısıdır. Log4Shell kimi hadisələrdə hansı məhsulların təsirləndiyini tez müəyyən etməyə kömək edir və təchizat zənciri riskini azaldır.
