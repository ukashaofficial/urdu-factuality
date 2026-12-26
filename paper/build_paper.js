const fs=require('fs'),path=require('path'),d=require('docx');
const D=__dirname,F="Times New Roman";
const run=(t,o={})=>new d.TextRun({text:t,...o});
const P=(t,o={})=>new d.Paragraph({children:[run(t,o.r)],alignment:o.a||d.AlignmentType.JUSTIFIED,spacing:{after:80},indent:o.i,keepNext:!!o.k});
const H=(t,l=1)=>new d.Paragraph({text:t,heading:l==1?d.HeadingLevel.HEADING_1:d.HeadingLevel.HEADING_2});
const Cap=t=>new d.Paragraph({children:[run(t,{size:17})],spacing:{before:60,after:160},alignment:d.AlignmentType.LEFT});
const COL=4535,FULL=9360;
function T(widths,rows){const b={style:d.BorderStyle.SINGLE,size:6,color:"000000"},n={style:d.BorderStyle.NONE,size:0,color:"FFFFFF"};
 return new d.Table({columnWidths:widths,width:{size:widths.reduce((a,c)=>a+c),type:d.WidthType.DXA},rows:rows.map((r,i)=>new d.TableRow({cantSplit:true,tableHeader:i==0,children:r.map((c,j)=>new d.TableCell({width:{size:widths[j],type:d.WidthType.DXA},margins:{left:60,right:60},
 borders:{left:n,right:n,top:i==0?b:n,bottom:(i==0||i==rows.length-1)?b:n},children:[new d.Paragraph({children:[run(c,{size:16,bold:i==0})]})]}))}))});}
const Fig=(f,w,h,c)=>[new d.Paragraph({keepNext:true,alignment:d.AlignmentType.CENTER,children:[new d.ImageRun({type:"png",data:fs.readFileSync(path.join(D,'figures',f)),transformation:{width:w,height:h}})]}),Cap(c)];
const dim=f=>{const b=fs.readFileSync(path.join(D,'figures',f));return [b.readUInt32BE(16),b.readUInt32BE(20)]};
const fig=(f,w,c)=>{const [x,y]=dim(f);return Fig(f,w,Math.round(w*y/x),c)};
const C=d.AlignmentType.CENTER;
const head=[P("Script or Mixing? A Matched-Pair Study of Closed-Book Claim Verification in Urdu",{a:C,r:{bold:true,size:30}}),
 P("Ukasha Zaheer, Inam ul Hassan, Kinza Batool, Ashna Bashir",{a:C,r:{bold:true}}),P("[Affiliations and e-mails to be added]",{a:C}),
 P("Working draft, 26 December 2026. Study design only: no model results have been collected.",{a:C,r:{italics:true,size:18}})];
const body=[
H("Abstract"),
P("Urdu is written in Perso-Arabic script and in Roman letters, and Roman Urdu is often mixed with English. A performance gap between these forms can come from the script, from the English words, or from differences in content. We describe a matched-pair design that separates the first two. Each fact appears as a Supported and a Refuted claim in standard Urdu (UR), pure Roman Urdu (RU) and mixed Roman Urdu (RMIX). Two open-weight models verify every claim without retrieval. The confirmatory contrast is RMIX minus RU; RU minus UR is secondary. Results will be reported after registration and data collection."),
H("1 Introduction"),
P("Formal Urdu uses the Perso-Arabic script, conventionally in the Nastaliq style. Informal writing often uses Roman Urdu, which has no fixed spelling, and writers tend to insert English nouns and technical terms. Testing a model in one form may therefore overstate or understate its performance in another. We treat this as a measurement question and do not assume a direction of effect."),
P("Our contributions are planned as: (i) a matched-pair evaluation set in three written forms; (ii) a registered analysis separating mixing from script; (iii) released code, procedure and, where licences allow, items."),
H("2 Related Work"),
P("Faheem et al. (2026) compare standard and Roman Urdu on medical multiple-choice questions. In the zero-shot setting, GPT-5-Nano scores 1.61 points higher on Roman Urdu and Gemini 2.0 Flash Lite 2.26 points lower. English medical terms are kept in both variants, so script and mixing are not separated. Raja (2026), a preprint, reports sentiment accuracies of 83.9% (Roman), 77.5% (Nastaliq) and 75.8% (code-switched) on three different corpora, and shows that label errors affect the gap. Jamil and Rafi (2026) find lower safety recall for mixed and transliterated prompts, without a Perso-Arabic condition. Kara-Isitt et al. (2026) report label instability across scripts in hate-speech detection."),
P("UrduFactCheck (Ahmad et al., 2025) provides 1,006 translated claims in Urdu script and evaluates twelve models on factual question answering. Jamil et al. (2026) measure tokenization cost differences between Urdu and Roman Urdu. Khan and Akter (2026) study idioms in both scripts. SWORD (Park et al., 2026) uses distorted Wikidata facts across languages, and Singh (2026) probes hallucination in Hinglish. Table 1 summarises the closest work."),
P("Table 1: Closest studies.",{a:d.AlignmentType.LEFT,k:1,r:{bold:true,size:17}}),
T([1400,1350,850,935],[["Study","Task","Parallel facts","Mixing isolated"],["Faheem et al.","Medical QA","Yes","No"],["Jamil and Rafi","Safety","Yes","Roman only"],["Kara-Isitt et al.","Hate speech","Partly","No"],["Ahmad et al.","Fact-checking","One form","n/a"],["Raja","Sentiment","No","No"],["This study","Claim verification","Yes","Yes (planned)"]]),
P("In the sources reviewed to date we found no study combining parallel facts, all three forms and claim verification. The search is still being completed, and we make no priority claim.",{}),
H("3 Research Questions"),
P("RQ1: How does Urdu-English mixing affect verification when script is held constant? RQ2: How does accuracy differ between Perso-Arabic and Roman script when no English is mixed in? RQ3: Are estimates consistent across models, prompts and label orders? All tests are two-sided. The RMIX-UR comparison is not interpreted because both factors change."),
H("4 Evaluation Set"),
P("Figure 1 shows the design and Figure 2 the construction steps."),
...fig("fig1_design.png",300,"Figure 1: Within-item design. M = RMIX - RU (mixing); S = RU - UR (script)."),
...fig("fig2_pipeline.png",300,"Figure 2: Planned construction and evaluation pipeline."),
P("Source sentences come from English Wikipedia with title, revision ID, URL and exact sentence recorded. Candidates are sampled by pageviews into head and tail strata, at most one pair per article. The Refuted claim changes exactly one element to a plausible alternative of the same type, without negation. Items are never chosen or dropped because of model behaviour."),
P("UR is written directly in Urdu. RU is transliterated from UR and hand-corrected using a fixed spelling sheet. RMIX replaces 30-50% of RU content words with English. A frozen loanword list is treated as Urdu in all forms. Digits are Western in every form."),
P("Table 2: Illustrative development item (not analysed).",{a:d.AlignmentType.LEFT,k:1,r:{bold:true,size:17}}),
T([800,3735],[["Form","Supported claim"],["EN","K2 is located in the Karakoram mountain range."],["UR","کے ٹو سلسلہ کوہ قراقرم میں واقع ہے۔"],["RU","K2 silsila koh Karakoram mein waqay hai."],["RMIX","K2 Karakoram mountain range mein waqay hai."]]),
P("Two native speakers (co-authors who write no items and are blind to labels) rate naturalness (1-5) and confirm that the forms state the same fact; forms averaging below 3 are rewritten or the pair is dropped. A bilingual co-author who writes no items audits all pilot labels and 100 main-set labels. Agreement is reported as raw agreement and weighted kappa. Because raters and auditor are co-authors, they are not independent of the study team; this is disclosed as a limitation."),
H("5 Method"),H("5.1 Models and Scoring",2),
P("We use Qwen3.5-9B (revision c2022362) and Gemma 4 12B-it (revision 43c9d014) with 4-bit quantization. Each claim is presented with an English instruction. Three paraphrases and two label orders give six runs per claim and form. No text is generated: the label with the larger next-token logit is the verdict, and ties count 0.5. Weights revision, chat-template hash, quantization and hardware are recorded."),
H("5.2 Analysis",2),
P("The unit is the pair. Accuracy is the share of correct verdicts over both claims and six runs. For each model we report the mean paired difference, a 95% bootstrap interval (10,000 resamples) and a sign-flip permutation test. The confirmatory claim requires both models to show M in the same direction at two-sided 0.05 (intersection-union). S is secondary; equivalence within 8 points is tested only if the sample supports it. A non-significant result is not reported as no effect."),
P("Secondary outcomes are pair discrimination, both-claims-correct accuracy and signed log-odds margin. We also report the share of 'True' answers per form, to expose constant-answer behaviour, and tokens per claim per form as a descriptive measure. A model must reach 65% English accuracy; cells near chance are marked floor-limited."),
H("5.3 Sample Size",2),
P("The minimum confirmatory set is 215 pairs and the cap is 450, further limited by a pre-declared authoring budget. With fewer than 215 pairs the study is reported as exploratory. Figure 3 and Table 3 give normal-approximation planning values; the pilot supplies the actual standard deviation of paired differences."),
...fig("fig3_power.png",290,"Figure 3: Planning curves (80% power, two-sided 0.05). These are calculations, not results."),
P("Table 3: Minimum detectable difference in points.",{a:d.AlignmentType.LEFT,k:1,r:{bold:true,size:17}}),
T([935,900,900,900,900],[["Pairs","0.30","0.35","0.40","0.45"],["215","5.7","6.7","7.6","8.6"],["300","4.9","5.7","6.5","7.3"],["450","4.0","4.6","5.3","5.9"]]),
H("6 Results"),
P("Not yet available. Table 4 is the reporting shell; it will be filled only from registered runs.",{}),
P("Table 4: Primary and secondary contrasts (pending).",{a:d.AlignmentType.LEFT,k:1,r:{bold:true,size:17}}),
T([1400,800,1335,1000],[["Model","Contrast","Effect (95% CI)","p"],["Qwen3.5-9B","M","pending","pending"],["Gemma 4 12B","M","pending","pending"],["Qwen3.5-9B","S","pending","pending"],["Gemma 4 12B","S","pending","pending"]]),
H("7 Limitations"),
P("Conclusions will apply to two quantized models, one task, English instructions and Wikipedia facts. Transliteration may make RU look mechanical, a single author writes the items, and the raters and auditor are co-authors. The sample cannot resolve differences of one or two points. Font and calligraphic rendering are not manipulated. No causal claim about tokenization is made."),
H("8 Ethics and Release"),
P("No personal data are collected.  Wikipedia-derived items will be released under CC BY-SA 4.0 with attribution and a change notice, and code under an open licence. AI assistance in drafting text, code or items will be disclosed as the venue requires."),
H("Author Contributions (planned)"),
P("Ukasha Zaheer: conceptualization, item writing, software, analysis, original draft. Inam ul Hassan: label audit, review and editing. Kinza Batool: naturalness and meaning rating, methodology review, editing. Ashna Bashir: naturalness and meaning rating, literature verification, editing. This statement will be updated to match the work actually done, and all authors will approve the final version."),
H("References"),
...["Sarfraz Ahmad et al. 2025. UrduFactCheck: An agentic fact-checking framework for Urdu with evidence boosting and benchmarking. Findings of EMNLP 2025, 22788-22802.",
"Ali Faheem, Faizad Ullah, Muhammad Hammad, Ahmed Hassan, Muhammad Sohaib Ayub and Asim Karim. 2026. U-MIRAGE: Benchmarking chain-of-thought reasoning for Urdu medical QA. AbjadNLP 2026, 453-460.",
"Waleed Jamil and Saima Rafi. 2026. Code-switching as a safety failure mode in large language models. AbjadNLP 2026, 295-300.",
"Waleed Jamil, Saima Rafi and Yanchao Yu. 2026. Token cost inequality: Measuring tokenization disparities across scripts in Roman Urdu and Urdu. GEM 2026, 563-573.",
"Fawzia Z. Kara-Isitt, Sonal Khosla and Stephen Swift. 2026. Unseen harm: Measuring cross-script safety inconsistency. WOAH 2026, 49-62.",
"Muhammad Farmal Khan and Mousumi Akter. 2026. Evaluating large language models on Urdu idioms. Findings of EMNLP 2026, 24956-24969.",
"Sanghyeok Park, Minji Kang, Hosung Kwak and Jinhyuk Yun. 2026. SWORD: Wikidata-based distortions reveal hidden cross-lingual inconsistencies in LLM factual error rejection. arXiv:2609.09349.",
"Yousaf Khawar Raja. 2026. Does script matter? Evaluating large language models for Urdu sentiment analysis. Zenodo preprint.",
"Tanveer Singh. 2026. Does the truthfulness signal survive code-mixing? arXiv:2609.22138."].map(t=>new d.Paragraph({children:[run(t,{size:17})],indent:{left:280,hanging:280},spacing:{after:60}}))];
const hs=(sz)=>({run:{font:F,size:sz,bold:true,color:"000000"},paragraph:{spacing:{before:160,after:80},keepNext:true}});
const page={size:{width:11906,height:16838},margin:{top:1134,bottom:1134,left:1134,right:1134}};
const doc=new d.Document({styles:{default:{document:{run:{font:F,size:20}},heading1:hs(23),heading2:hs(21)}},sections:[
 {properties:{page},children:head},
 {properties:{page,type:d.SectionType.CONTINUOUS,column:{count:2,space:454}},footers:{default:new d.Footer({children:[new d.Paragraph({alignment:C,children:[new d.TextRun({children:[d.PageNumber.CURRENT]})]})]})},children:body}]});
d.Packer.toBuffer(doc).then(b=>fs.writeFileSync(path.join(D,'urdu_paper_draft.docx'),b));
