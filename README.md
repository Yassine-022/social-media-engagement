# Does post format predict engagement?

**2,000 posts · 4 formats · 6 pairwise comparisons**

In this team project at OFPPT, we compared interactions on carousel, image, text and video posts across Instagram, TikTok, X and YouTube. This repository turns the classroom notebook into a repeatable Python analysis. The unit of analysis is one post.

## Architecture

```mermaid
flowchart LR
    A[CSV or seeded demo] --> B[Remove missing rows]
    B --> C[Filter on engagement rate]
    C --> D[Sum likes, comments and shares]
    D --> E[Group by format]
    E --> F[ANOVA and effect size]
    E --> G[Tukey intervals for six pairs]
```

## Results on the original sample

| Step | Result |
| --- | ---: |
| Rows read | 2,000 |
| Posts after filtering | 1,872 |
| F statistic with 3 and 1,868 degrees of freedom | 0.7973 |
| p-value | 0.4953 |
| Share of variation explained by format, η² | 0.13% |

At the 5% level, we found insufficient evidence of a difference in average total interactions. All six adjusted intervals include zero. See [format summaries](study_formats.csv) and [pairwise intervals](study_tukey.csv). A positive difference means the first format averaged more interactions.

**Why two metrics?** The notebook used the engagement rate to flag outliers outside 1.5 interquartile ranges from the quartiles. It then compared absolute interaction counts. This reproduces that choice. Account size, exposure and platform mix may affect those totals. Results are observational and do not establish that formats are interchangeable. ANOVA assumes independent observations and similar within-group variances.

## Run locally

Python 3.11, from this directory in a virtual environment:

```sh
python -m pip install -r requirements.txt
python analysis.py
python -m unittest -v
```

The default demo generates 160 fictional posts. To reproduce the study with your own licensed copy of the input:

```sh
python analysis.py path/to/social_media_viral_content_dataset.csv --out reports
```

Required columns are `content_type` (carousel, image, text or video), `engagement_rate`, `likes`, `comments` and `shares`. As in the original notebook, a missing value in **any** input column removes the row. The script exports group summaries, ANOVA and Tukey HSD results without copying individual posts.

Team coursework · Python adaptation for [Mohammed Yassine BELARBI](https://github.com/Yassine-022)
