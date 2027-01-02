# doughjo-bundles

Product bundles for [Doughjo](https://github.com/skomp/doughjo), a Claude Code plugin that coaches people through baking experiments. The plugin knows nothing about any product. Everything a coach needs for one product (recipes, steps, background knowledge, questions and what to judge) is in a bundle here. Bundles hold JSON and text only, no code.

| Bundle | Version | Product | State |
|---|---|---|---|
| [`broetchen`](broetchen/) | 0.2.0 | German bread rolls (Brötchen) | Two professional source references; the executable same-day scaffold remains an untested hypothesis |

`catalog.json` is the list Doughjo reads to find them.

### Brötchen: professional reference recipes

- [With roll improver (Sächsische Bäckerfachschule)](broetchen/knowledge/reference-school-direct.md)
- [Without roll improver, long fermentation (Sächsische Bäckerfachschule)](broetchen/knowledge/reference-school-long.md)

The coach starts with the appropriate source, then derives a personal recipe from it.
The existing `direct-baseline` is retained as an executable compatibility scaffold, not
as a professionally sourced recipe. The long-fermentation source is reference-only
until the engine supports its distinct workflow ([Doughjo #11](https://github.com/skomp/doughjo/issues/11)).
Neither reference provides a complete executable home-baking plan.

## Validate

Check out `skomp/doughjo` beside this repository, then:

```sh
../doughjo/bin/doughjo bundle validate broetchen
```

`broetchen` needs a Doughjo that knows the keys `settings`, `emergency` and `formula_titles`. An older one refuses the bundle and names them. The format has no key for a minimum version.

A valid bundle is well formed. That does not show that a recipe works.

## Test

```sh
python3 -m unittest discover -s tests -t .
```

Python 3.11 or later, nothing to install. The tests look for the plugin at `$DOUGHJO_REPO`, then at `../doughjo`. Without it, the validator and plan tests are skipped with a message and the others still run.

## Add a bundle

1. Create a folder named after the bundle id. The [bundle format guide](https://github.com/skomp/doughjo/blob/main/docs/bundle-format.md) describes the files and has a small example to copy.
2. Add an entry to `catalog.json`. Its `id`, `version` and `title` must equal `id`, `version` and `name` in `bundle.json`.
3. Write every text people see in English and German, and give every step a sign of readiness.
4. List only sources you have opened. Label rules of thumb, and give an untested recipe the status `hypothesis`.
5. Run the validator and the tests, and add a row to the table above.

Raise `version` in both files whenever anything in a bundle changes.

## Licence

[MIT](LICENSE).
