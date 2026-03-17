# Nuclear-Fuel-Rod-Analysis-Tools
## Nuclear Fuel Rod Reliability Monitoring System

This project is an automated engineering analysis tool designed to evaluate the reliability and fabrication quality of nuclear fuel rods. The system was developed to demonstrate how Python-based data analysis and automation can support engineering workflows similar to those used in nuclear fuel reliability programs at nuclear utilities and reactor vendors.

The tool processes fabrication datasets containing measurements for large numbers of fuel rods and performs automated reliability evaluations. These datasets include key parameters such as rod length, pellet diameter, cladding thickness, pellet density, operating temperature, fabrication vendor, and batch number. Each row of the dataset represents a single fuel rod, allowing the system to analyze large production batches efficiently.

The project begins by generating a simulated dataset containing 1,000 fuel rods using statistical distributions that approximate realistic manufacturing tolerances. This synthetic dataset allows the analysis pipeline to be tested and demonstrated without requiring proprietary nuclear industry data.

Once the dataset is provided to the script, the system performs several automated engineering analyses. The pipeline evaluates fabrication quality by identifying manufacturing defects based on tolerance limits applied to key geometric parameters. It then calculates defect rates and reliability metrics for each fuel vendor, allowing performance comparisons across vendors supplying fuel to the reactor fleet.

In addition to vendor analysis, the system evaluates fabrication quality at the batch level. Manufacturing batches are analyzed individually to detect localized production issues that could indicate problems in fabrication processes or equipment.

To validate observed defect rates, the project incorporates a Monte Carlo simulation that generates additional synthetic fuel rods using random variation around measured parameters. This simulation predicts expected defect rates based on manufacturing variability and compares them with observed defect rates from the dataset.

The script automatically generates engineering visualizations, including vendor reliability plots, batch quality comparisons, manufacturing defect distributions, and Monte Carlo simulation results.

Finally, the pipeline produces both an Excel analysis report and a formatted PDF engineering report summarizing the results. These reports contain reliability tables, statistical results, and graphical analysis that replicate the type of documentation used in engineering evaluations of nuclear fuel performance.

This project demonstrates the application of Python for engineering data analysis, reliability monitoring, statistical simulation, and automated technical reporting.

