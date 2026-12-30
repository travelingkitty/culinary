# Announcing a result in all of sauce

*December 30, 2026*

Earlier today we released one soup. We are now releasing sauce.

**The result.** A sauce is a liquid that has been persuaded to stay. There are only so many liquids, and only so many ways to persuade one. Cross fifteen liquids with nine kinds of persuasion and you get a table of 135 squares. We have filled it in.

- **711 manuscripts** in **102 families**, each a recipe with quantities, method and allergens
- **19 known sauces** land in their own squares, including béchamel, velouté, hollandaise and mayonnaise
- **83 families are predicted.** We know no standard name for them
- **30 squares are forbidden** by our rules, each with a stated reason
- **3 squares are forbidden by our rules and exist anyway**

[Open the table](https://travelingkitty.github.io/culinary/sauce/) · [Read the index](INDEX.md) · [Run the checker](verify.py)

**The soup was in there.** When the table was finished, [Coffee Soup](../recipes/001-coffee-soup.md) turned up as a special case: coffee, crossed with puree. A good general theory should contain the earlier result. This one contains lunch. The table supplied the coffee and the sweet potato. The coconut, miso and sesame were our own idea.

**The anomalies.** Our rules say acid curdles custard and milk cannot be boiled down. Lemon curd, zabaglione and dulce de leche have not read our rules. Sugar, butter and whisking rescue all three. We have left them in the table, marked, as the most promising evidence that we are wrong about something.

**What has been verified.** A [program](verify.py) read all 711 manuscripts and checked proportions, cooking temperatures, allergens and numbering. It reported no failures. We then sabotaged eleven recipes on purpose, and it caught all eleven.

**What has not been verified.** Whether any of it is nice. Tastings to date: zero. A computer can confirm that a coffee hollandaise contains the right amount of butter. It cannot confirm that this was a good idea.

**On scale.** OpenAI's October release in mathematics contained 722 manuscripts. Ours contains 711. We could have loosened a rule to close the gap, and chose not to compromise the sauce.

**On Navier-Stokes.** We make no claims about the equations of viscous flow. Several of these manuscripts are, however, viscous.

**What we need from you.** 711 people with a whisk. Open the table, press *Assign me a sauce to verify*, make it, and [tell us what happened](https://github.com/travelingkitty/culinary/issues). At one sauce a day, one person could finish in just under two years.

## Fine print

The table is complete for the liquids, structures and rules we chose, and we chose them. It is not every sauce on Earth: pesto, mole, soy sauce and gravy made by someone's grandmother are all outside it. "Predicted" means we know no standard name, not that nobody has made it. The manuscripts were generated from standard cooking ratios by a [short program](generate.py), which is why they read like siblings. Check the labels on what you buy, since stock, miso and mustard can contain allergens we cannot see.

Not affiliated with or endorsed by OpenAI or Anthropic.
