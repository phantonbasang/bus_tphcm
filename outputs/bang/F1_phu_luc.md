# F1, phụ lục: khoảng Wilson, bootstrap, bootstrap theo cụm trạm đi, kiểm chéo statsmodels

Mức 98,33% một phía như bản chính (% với K1, K4; mét với K2). Bootstrap 2000 lần, hạt giống 20261209 (bootstrap phân vị trước, bootstrap cụm sau, cùng một bộ sinh số). Cụm = trạm đi.

| gia_thuyet | wilson_9833 | bootstrap_9833 | bootstrap_cum_9833 | statsmodels_p | statsmodels_can | loai_can |
|---|---|---|---|---|---|---|
| K1 | 68.3 | 68.3 | 68.1 | < 0,001 | 68.3 | dưới |
| K2 | nan | 209.0 | 208.0 | < 0,001 | nan | dưới |
| K4 | 7.1 | 7.0 | 6.8 | 0,741 | 7.1 | trên |
