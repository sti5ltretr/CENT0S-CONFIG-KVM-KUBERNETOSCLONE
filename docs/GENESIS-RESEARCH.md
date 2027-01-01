# CurrenTek Genesis research

This note covers the technology in the CurrenTek Genesis whitepaper, the healthcare digital-twin direction, and the carbon-quantum-dot and graphene electrode path. It separates what the whitepaper claims, what published research supports, and what is still unbuilt.

Genesis, as written in the uploaded whitepaper, is a wellness digital twin. A later healthcare system would need clinical validation and medical-device review before it could diagnose, treat, or monitor disease.

## 1. What Genesis is today

The whitepaper describes three layers.

**Biological Metadata Ledger.** Wearable PPG, EMG, and ECG produce a local Biometric Telemetry Signature. EQS-HBC is the preferred body link. If that hardware is absent, the devices fall back to ordinary encrypted wireless. Opt-in Wi-Fi channel sensing on the owner's own network can add motion context.

**Neural Control Layer.** An OpenBCI and BrainFlow headband recognizes a few trained mental commands and sends them to Home Assistant. The whitepaper is explicit that this recognizes trained signals. It does not read free-form thoughts.

**Zero-Knowledge Privacy Vault.** Feature extraction stays on the device or home hub. A partner may receive an approved proof, such as an activity threshold, without the raw waveform. The whitepaper also notes that a proof shows a computation was done correctly on the device's data. It does not, by itself, prove the sensor was honest. Device signing and anomaly checks are the stated complement.

Phase 0 is named Genesis: node mint, onboarding, attribute build, and four launch features (mood lighting, focus mode, sleep scene, quests).

## 2. Body-coupled communication

### IEEE 802.15.6

IEEE 802.15.6 is the wireless body area network standard. Its human-body-communication PHY is centered at 21 MHz, with about 5.25 MHz of bandwidth, and data rates from 164 kb/s to 1.3 Mb/s. The standard's confidentiality and authentication live at the MAC layer, including AES and key establishment. The PHY itself is a transport, and the standard allows unsecured frames if that security level is selected.

Sources:

- Sana Ullah, Manar Mohaisen, Mohammed A. Alnuem, "A Review of IEEE 802.15.6 MAC, PHY, and Security Specifications," 2013. https://journals.sagepub.com/doi/10.1155/2013/950704

### EQS-HBC

Electro-quasistatic human body communication is a research method, associated strongly with Purdue University's SPARC lab and the spin-off Ixana. It uses the body as a lossy conductor and dielectric. At low frequency, below the radiating regime used by ordinary radios, the field stays close to the body.

Published results that matter for Genesis:

- EQS leakage from an on-body transmitter has been reported as detectable only within about 0.15 m, while the body itself leaks on the order of 0.01 m, compared with more than 5 m for on-body electromagnetic wireless. Das et al., Scientific Reports, 2019. https://www.nature.com/articles/s41598-018-38303-x
- Ixana's Shovan Maity has described EQS-HBC rates up to about 30 Mb/s at under 10 pJ/bit, and confinement within about 15 cm of the body. Those figures are research and product claims from that group, and a consumer Genesis board would still have to measure its own leakage.
- A 415 nW secure node combined EQS physical confinement with AES-256. Maity et al., "Sub-µWRComm."
- Inter-body coupling is a real attack path: a nearby person's body can capacitively couple to the wearer. Physical confinement reduces casual eavesdropping. It does not replace encryption. "Inter-body coupling in electro-quasistatic human body communication," 2021. https://pmc.ncbi.nlm.nih.gov/articles/PMC7902665/
- IEEE 802.15.6 HBC at 21 MHz leaks more than sub-10 MHz EQS operation. One Purdue measurement reported about 40 dB more leakage at the 21 MHz standard frequency than at EQS frequencies, for the setup they tested.

The simplified circuit used in the project images matches the published EQS model: a transmitter electrode couples into the body, the body has tissue resistance, and the return path is capacitive through the floating device ground and earth ground. Received voltage depends on electrode contact, ground-plane size, posture, and distance along the body. A Genesis implementation needs those measurements on its own hardware.

EQS-HBC is a communication channel. It is not, in the papers reviewed here, a method for mapping hemoglobin iron density. Blood and tissue conductivity affect the channel. That is different from a calibrated iron measurement.

## 3. Biosignals the twin can actually use

| Signal | What it is | Genesis use in the whitepaper | Practical limit |
| --- | --- | --- | --- |
| PPG | Optical blood-volume pulse | Heart rate, HRV, sleep and recovery trends | Motion and skin tone affect optical readings |
| ECG | Heart electrical rhythm | Higher-fidelity heart features | Needs stable skin electrodes |
| EMG | Muscle electrical activity | Effort and gesture | Placement and sweat change the signal |
| EEG | Scalp electrical activity | Trained command buttons | Noisy; accuracy varies by person and session |
| Wi-Fi CSI | Channel changes on a radio link | Opt-in motion, and research estimates of breathing while still | Experimental; not a medical measurement |

The prototype photo supplied with this request shows a discrete board labeled "PPG to decimal decoder / nibble output" and "8 bit shift registers." That board is a logic and readout prototype. It is not a graphene electrode and not an EQS-HBC transceiver. A fabrication package for that board would need the schematic, the chip markings, and measured dimensions. Those were not in the upload, so no Gerber or laser-cut board file was generated from the photo.

## 4. Healthcare digital twins

A healthcare digital twin is a model that updates from a person's measurements and is used to reason about that person's state. Reviews from 2024 through 2026 describe wearables as the data source, and they also list the open problems: sensor validity, uncertainty, and weak clinical verification.

Relevant reviews:

- Johnson and Saikia, "Digital Twins for Healthcare Using Wearables," Bioengineering, 2024. https://www.mdpi.com/2306-5354/11/6/606
- "Multi-omics analytics and biosensors to enable digital twin platforms for P4 medicine," Device, 2025. https://www.cell.com/device/fulltext/S2666-9986(25)00330-8
- "Digital twins meet AI-powered wearable biosensors," Array, 2026. The review stresses verification, validation, and uncertainty before a twin is used for a clinical action.

For Genesis, the honest near-term twin is the whitepaper twin: local trends, opt-in home automations, and proofs about activity. A healthcare twin would add:

1. A defined clinical question, such as overnight rhythm screening, with a reference device for comparison.
2. Electrodes and optics whose signal quality is measured against that reference.
3. A record of missing data, motion artifact, and confidence.
4. A regulatory determination. In the United States, software or a wearable intended to diagnose, cure, mitigate, treat, or prevent disease is generally a medical device. The current whitepaper stays outside that line by limiting claims to wellness estimates.

Carbon materials can improve the sensor. They do not, by themselves, make the twin clinical.

## 5. Graphene electrodes

Graphene and laser-induced graphene are the strongest near-term material path for Genesis ECG and EMG electrodes.

**Flexible graphene ECG.** Graphene films, graphene paper, and graphene textiles have recorded P, QRS, and T waves. One textile electrode study reported stable ECG over seven days of wear, with SNR up to about 29.2 dB in that test. The same paper notes that graphene can adhere poorly to some stretch substrates and that dry contact impedance is a design problem. Sensors, 2016. https://www.mdpi.com/1424-8220/16/11/1833

**Laser-induced graphene.** A CO2 laser at 10.6 µm can convert polyimide film into porous graphene in one patterning step, with the drawing coming from a computer file and no mask. The local heat breaks C-O, C=O, and N-C bonds and leaves a porous carbon network. That porosity helps electrode area. Bare LIG on polyimide is not very breathable for long wear, so published patches often transfer the pattern onto a softer elastomer.

Published LIG wearable results include:

- Dry ECG and EMG electrodes whose traces can approach gel Ag/AgCl quality in the cited lab setups.
- Sweat sensing for pH, ions, glucose, lactate, and uric acid, usually with a paper or microfluidic sampler and a separate electrochemical measurement.
- Multimodal patches that combine ECG, hydration, and temperature on one laser-patterned substrate.

Reviews:

- "Laser-Induced Graphene Based Flexible Electronic Devices," 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC8869335/
- "Recent advances in laser-induced-graphene-based soft skin electronics for intelligent healthcare," 2024. https://www.oaepublish.com/articles/ss.2024.20
- "Laser-Scribed Graphene for Human Health Monitoring," 2024. https://pubmed.ncbi.nlm.nih.gov/38869567
- "Laser-Induced Graphene for Early Disease Detection: A Review," 2025. Early-detection claims in that literature are research results, not a cleared Genesis feature.

The SVG templates in `projects/currentek-genesis/laser/` are the laser files for a first electrode coupon. Each laser still needs a scrap calibration. After patterning, the coupon needs a lead, insulation, and a comparison against a known ECG electrode before it is worn as part of Genesis.

## 6. Carbon quantum dots and graphene quantum dots

Carbon dots and graphene quantum dots are carbon nanoparticles, typically under 10 nm, with fluorescence that depends on size, surface chemistry, and doping. Reviews treat them as lower-toxicity optical labels compared with many metal-containing quantum dots, and they are used in sweat and wound optical sensors where a color or brightness change can be read under light.

For electrodes, one published composite used boronic-acid-modified carbon dots in PDMS with glycerol. The reported best mix was about 10% modified carbon dots, 16% glycerol, and 74% PDMS. The authors reported conductivity near 9.6e-3 S/cm, impedance near 964 kΩ at 1 kHz, ECG SNR of 36.75 dB against 39.98 dB for their Ag/AgCl reference, and usable recordings across three weeks. A related biocompatibility note reported some in-vitro cytotoxicity and called for a standard fibroblast dose study. That is a materials result, not a finished Genesis electrode.

Sources:

- "Flexible PDMS Composite Electrodes with Boronic Acid-Modified Carbon Dots for Surface Electrophysiological Signal Recording," ACS Applied Electronic Materials, 2024. https://doi.org/10.1021/acsaelm.3c01617
- Duarah et al., wearable optical sensors review, Advanced Healthcare Materials, 2026, including carbon dots and graphene quantum dots for sweat and wound optical sensing. https://advanced.onlinelibrary.wiley.com/doi/10.1002/adhm.202504419
- Frontiers in Sensors, 2026 review of carbon-nanomaterial wearable sensors, including graphene, carbon dots, and graphene quantum dots, and the translation problems of drift, fouling, and safety. https://www.frontiersin.org/journals/sensors/articles/10.3389/fsens.2026.2048686/abstract

A practical split for Genesis:

- Graphene or LIG for the conductive ECG and EMG contact.
- Carbon dots or graphene quantum dots later, if an optical sweat or wound coupon is added.
- The digital twin consumes the extracted features: heart rate, HRV, EMG envelope, electrode contact quality. It does not need the raw optical spectrum on a chain or an NFT.

This note does not include a synthesis recipe. Making dots or graphene in a lab is a separate chemical process with its own safety controls, and the Genesis path can start from purchased film and a laser coupon.

## 7. How the pieces fit a later healthcare twin

```text
skin contact
  LIG or graphene electrode  -> ECG / EMG front end
  optical PPG                -> pulse and HRV
  optional carbon-dot patch  -> optical sweat or wound cue
        |
        v
on-device feature extraction
  contact quality, heart rate, HRV, motion flag
        |
        +--> local twin and home automations
        +--> approved zero-knowledge proof
        |
        optional later clinical path
          reference comparison, uncertainty, regulatory review
```

EQS-HBC, if the hardware is built, moves those features between devices on the same body. Encryption stays on even when the physical link is confined. Wi-Fi channel sensing stays on the owner's enrolled network and stays off unless opted in.

## 8. What to build next on the hardware side

1. Identify the chips on the prototype board and draw the schematic from the actual markings.
2. Laser one LIG ECG coupon from `ecg-electrode-pair.svg` and compare it with a gel electrode on the same person, at rest.
3. Keep EQS-HBC as a separate experiment: two battery devices, measured receive level versus distance, and a leakage check at a short standoff.
4. Feed only derived features into the twin. Keep raw waveforms local.
5. Leave diagnosis, iron-density mapping, and packet capture out of the Genesis claims until each one has its own evidence.

## 9. Genesis artwork

The owner filed three images with CurrenTek Genesis. They are stored in `projects/currentek-genesis/artwork/`, and the catalog is `projects/currentek-genesis/artwork/CATALOG.md`.

- `genesis-node-001-digital-twin.jpg` is the Genesis Node 001 visual. Its IEEE body-area, EQS-HBC, bioelectric, cardiac, and ZKP panels match the whitepaper direction. The same poster also labels hemoglobin-iron mapping, Wi-Fi packet metadata intercept, and a Minsky Moment countermeasure. Those three labels are artwork claims. The whitepaper removed the Minsky trait, limits ambient sensing to channel changes on the owner's own network, and does not define an iron-density measurement.
- `the-one-nft-utility-token.jpg` is the Genesis ecosystem poster: one living NFT and utility token, with health, smart home, Wi-Fi, and multi-chain panels. The whitepaper still defines the NFT as a collectible access pass for a wellness system.
- `eqs-hbc-graphene-cqd-figure.jpg` is the hardware research figure. It pairs a graphene and carbon-quantum-dot device stack with an EQS body channel and a touchscreen receiver. The touchscreen half matches the published ToSCom EQS-HBC model, in which the body is a lumped channel below about 20 MHz and the link is meant for touch. The uploaded copy is low resolution.

## 10. Sources used from the upload

- CurrenTek whitepaper v1.0, 2026, uploaded as `CurrenTek_Whitepaper_2_e278.pdf`.
- Project images of EQS-HBC circuit models, intra-body and inter-body coupling, and the discrete PPG prototype board.
- Genesis artwork filed by the owner: the Node 001 digital twin, The One poster, and the EQS-HBC graphene and carbon-dot figure.
- The iPhone note was used only to see which claims had been mixed into CurrenTek. Those extra claims are listed in `docs/SEPARATION.md`.
