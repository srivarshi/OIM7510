# Design Practice — TV Show ERD

```mermaid
erDiagram
    shows {
        int     id           PK
        varchar title
        varchar genre
        varchar network
        int     premiere_year
    }

    seasons {
        int id        PK
        int show_id   FK
        int number
        int year
    }

    episodes {
        int     id          PK
        int     season_id   FK
        int     number
        varchar title
        date    air_date
        decimal rating
    }

    actors {
        int     id         PK
        varchar name
        int     birth_year
    }

    roles {
        int     show_id    FK
        int     actor_id   FK
        varchar character_name
    }

    shows   ||--o{ seasons  : "has"
    seasons ||--o{ episodes : "contains"
    shows   ||--o{ roles    : "features"
    actors  ||--o{ roles    : "plays"
```

One row in `shows` is one TV series. One row in `seasons` is one season of one show. One row in `episodes` is one episode inside a season. One row in `actors` is one person who appears on screen. One row in `roles` is one actor playing one character on one show — the primary key is `(show_id, actor_id)` because an actor plays at most one character per show.
