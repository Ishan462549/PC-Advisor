# PRE-BUILDER Advisor
Plan a desktop PC for gaming, editing or study with an INR budget. Use the offline browser interface or the Python chatbot.

## Example

Enter **gaming under 65k** to get a sample Ryzen 5 5600 and RTX 4060 build for **₹63,600**, leaving ₹1,400. [View the full component list](example_build.csv). Prices come from a sample catalogue.

## Open the interface
Choose **Code → Download ZIP**, extract the archive and double-click `index.html`. Use Chrome or Safari. It works offline without installation. If a preview shows only text, save the file and open it in a browser.

Pick a use and budget or send a short request such as “gaming under 65k”. Use Export CSV for your parts list. The budget field accepts exact amounts beyond the slider. Prices and compatibility checks are illustrative. This rule-based interface looks up optimal builds computed by advisor.py for each change in price or score. To refresh it after editing parts.csv, run python make_app.py with the dependencies installed.

## Optional Python workflow on macOS
Use Python 3.10 or newer. Open Terminal in the extracted project folder.
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python advisor.py
```
Try these messages, one per line:
```
gaming under 65k
editing
1 lakh
save
reset
study 40000
quit
```
The advisor remembers the last purpose and limit. Use one budget per message. Save writes the current recommendation to build.csv, replacing any previous export. See example_build.csv for the 65k gaming example. Run tests with `python -m unittest`.

## Design
pandas reads parts.csv. The program tries every combination of one item per category, discards mismatched sockets and memory generations, requires a GPU for CPUs without integrated graphics, then checks a 30% power margin. For PSUs, watts means capacity. Other parts list estimated load. Eligible builds are ranked by a weighted sum of CPU, graphics, RAM and storage points, with lower cost breaking ties. Study scores plateau at basic specifications. Exhaustive enumeration is practical for this small catalogue and grows multiplicatively with more options.

## Limits
This is a demonstration. Prices, scores and power figures are illustrative estimates, with no live pricing or measured benchmarks. The tower excludes peripherals, software and assembly. Check exact vendor PSU guidance, connectors, BIOS, cooling and physical fit before purchasing. Keyword parsing supports simple English requests. No trained model or API is used.
