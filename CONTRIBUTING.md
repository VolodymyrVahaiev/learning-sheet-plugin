# Contributing

Thanks for helping. Issues and pull requests are welcome.

## Before you start

- For anything bigger than a fix or a new topic map, open an issue first so we can agree on the approach.
- Keep the design shared by every sheet: new behaviour should be a content JSON option, not a fork of the template.

## Making a change

1. Fork the repo and create a branch.
2. Build the sample to check nothing broke (Python 3.8+, no packages):

   ```
   python3 skills/learning-sheet/scripts/build_sheet.py skills/learning-sheet/assets/sample-content.json -o /tmp/sample.html
   ```

   Do the same with `assets/example-study-sheet.json`. Open the result in a browser and check the console for errors.
3. If you add or change a content option, update `references/content-format.md` and the key lists in `build_sheet.py` in the same pull request.
4. Open a pull request that says what changed and why.

## Content

Topic maps and writing rules live in `skills/learning-sheet/references/`. Examples must be your own questions, never copied from a real exam. Facts must be correct and current: no version numbers, prices or limits you haven't checked.

## License

This project is MIT licensed and maintained by Volodymyr Vahaiev. By submitting a contribution you agree that it is licensed under the same MIT license.
