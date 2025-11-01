 
* Edit the FILE statement to reference the data file on your computer.
 
GET DATA  /TYPE = TXT
 /FILE = "C:\atusresp_0323.dat"
 /DELCASE = LINE
 /DELIMITERS = ","
 /ARRANGEMENT = DELIMITED
 /FIRSTCASE = 2
 /IMPORTCASE = ALL
 /VARIABLES =
TUCASEID A14 
TULINENO F8
TESPUHRS F8
TRDTIND1 F8
TRDTOCC1 F8
TRERNHLY F8
TRERNUPD F8
TRHERNAL F8
TRHHCHILD F8
TRIMIND1 F8
TRMJIND1 F8
TRMJOCC1 F8
TRMJOCGR F8
TRNHHCHILD F8
TRNUMHOU F8
TROHHCHILD F8
TRTALONE F8
TRTCC F8
TRTHHFAMILY F8
TRTNOCHILD F8
TRTNOHH F8
TRTO F8
TRTOHH F8
TRTOHHCHILD F8
TRTONHH F8
TRTONHHCHILD F8
TRTSPONLY F8
TRTSPOUSE F8
TRTUNMPART F8
TRWERNAL F8
TTHR F8
TTOT F8
TTWK F8
TUABSOT F8
TUYEAR F8 
TEABSRSN F8
TEERN F8
TEERNH1O F8
TEERNH2 F8
TEERNHRO F8
TEERNHRY F8
TEERNPER F8
TEERNRT F8
TEERNUOT F8
TEERNWKP F8
TEHRFTPT F8
TEHRUSL1 F8 
TEHRUSL2 F8 
TEIO1COW F8
TEIO1ICD F8 
TEIO1OCD F8 
TELAYAVL F8
TELAYLK F8
TELKAVL F8
TELKM1 F8
TERET1 F8
TESCHFT F8
TUBUS F8
TUBUS1 F8
TUBUS2OT F8
TUBUSL1 F8
TUBUSL2 F8
TUBUSL3 F8
TUBUSL4 F8
TUCC2 A8 
TUCC4 A8 
TUFWK F8
TUIO1MFG F8
TUIODP1 F8
TUIODP2 F8
TUIODP3 F8
TULAY F8
TULAY6M F8
TULAYAVR F8
TULAYDT F8
TULK F8
TULKAVR F8
TULKDK1 F8
TULKDK2 F8
TULKDK3 F8
TULKDK4 F8
TULKM2 F8
TULKM3 F8
TULKM4 F8
TULKM5 F8
TULKM6 F8
TULKPS1 F8
TULKPS2 F8
TULKPS3 F8
TULKPS4 F8
TUMONTH F8 
TRTCCC F8
TRTCCTOT F8
TRTCHILD F8
TRTCOC F8
TRTFAMILY F8
TRTFRIEND F8
TRTHH F8
TUDIS2 F8
TURETOT F8
TUSPABS F8
TUSPUSFT F8
TUSPWK F8
TREMODR F8
TUCC9 F8
TUDIARYDATE F8 
TUDIS F8
TUDIS1 F8
TRCHILDNUM F8
TUDIARYDAY F8
TRERNWA F8
TRHOLIDAY F8
TRSPFTPT F8
TRSPPRES F8
TRDPFTPT F8
TUFNWGTP F8
TESPEMPNOT F8
TESCHLVL F8
TESCHENR F8
TEMJOT F8
TELFS F8
TEHRUSLT F8 
TRYHHCHILD F8
TRWBMODR F8
TRTALONE_WK F8
TRTCCC_WK F8
TRLVMODR F8
TRTEC F8
TUECYTD F8
TUELDER F8
TUELFREQ F8
TUELNUM F8
TU20FWGT F8
.
VARIABLE LABELS
TEABSRSN "Edited: what was the main reason you were absent from your job last week?" /
TEERN "Edited: total weekly overtime earnings (2 implied decimals)" /
TEERNH1O "Edited: excluding overtime pay, tips, and commissions, what is your hourly rate of pay on your main job? (2 implied decimals)" /
TEERNH2 "Edited: excluding overtime pay, tips, and commissions, what is your hourly rate of pay on your main job? (2 implied decimals)" /
TEERNHRO "Edited: how many hours do you usually work per week at this rate?" /
TEERNHRY "Edited: hourly/non-hourly status" /
TEERNPER "Edited: for your main job, what is the easiest way for you to report your total earnings before taxes or other deductions: hourly, weekly, annually, or some other way?" /
TEERNRT "Edited: even though you told me it is easier to report your earnings another way, are you paid at an hourly rate on this job?" /
TEERNUOT "Edited: do you usually receive overtime pay, tips, or commissions at your main job?" /
TEERNWKP "Edited: how many weeks a year do you get paid?" /
TEHRFTPT "Edited: do you usually work more than 35 hours per week at your job(s)/family business?" /
TEHRUSL1 "Edited: how many hours per week do you usually work at your main job?" /
TEHRUSL2 "Edited: how many hours per week do you usually work at your other job(s)?" /
TEHRUSLT "Edited: total hours usually worked per week (sum of TEHRUSL1 and TEHRUSL2)" /
TEIO1COW "Edited: individual class of worker code (main job)" /
TEIO1ICD "Edited: industry code (main job)" /
TEIO1OCD "Edited: occupation code (main job)" /
TELAYAVL "Edited: could you have returned to work in the last seven days if you had been recalled?" /
TELAYLK "Edited: even though you expect to be called back to work, have you been looking for work during the last four weeks?" /
TELFS "Edited: labor force status" /
TELKAVL "Edited: could you have started a job in the last seven days if one had been offered?" /
TELKM1 "Edited: what are all of the things you have done to find work during the last 4 weeks? (first method)" /
TEMJOT "Edited: in the last seven days did you have more than one job?" /
TERET1 "Edited: do you currently want a job, either full or part time?" /
TESCHENR "Edited: are you enrolled in high school, college, or university?" /
TESCHFT "Edited: are you enrolled as a full-time or part-time student?" /
TESCHLVL "Edited: would that be high school, college, or university?" /
TESPEMPNOT "Edited: employment status of spouse or unmarried partner" /
TESPUHRS "Edited: usual hours of work of spouse or unmarried partner" /
TRCHILDNUM "Number of household children < 18" /
TRDPFTPT "Full time or part time employment status of respondent" /
TRDTIND1 "Detailed industry recode (main job)" /
TRDTOCC1 "Detailed occupation recode (main job)" /
TREMODR "Eating and Health Module respondent" /
TRERNHLY "Hourly earnings (2 implied decimals)" /
TRERNUPD "Earnings update flag" /
TRERNWA "Weekly earnings (2 implied decimals)" /
TRHERNAL "TRERNHLY: allocation flag" /
TRHHCHILD "Presence of household children < 18" /
TRHOLIDAY "Flag to indicate if diary day was a holiday" /
TRIMIND1 "Intermediate industry recode (main job)" /
TRLVMODR "Leave module respondent" /
TRMJIND1 "Major industry recode (main job)" /
TRMJOCC1 "Major occupation recode (main job)" /
TRMJOCGR "Major occupation category (main job)" /
TRNHHCHILD "Presence of own non-household child < 18" /
TRNUMHOU "Number of people living in respondent's household" /
TROHHCHILD "Presence of own household children < 18" /
TRSPFTPT "Full time or part time employment status of spouse or unmarried partner" /
TRSPPRES "Presence of the respondent's spouse or unmarried partner in the household" /
TRTALONE "Total time respondent spent alone (in minutes)" /
TRTALONE_WK "Total work- and nonwork-related time respondent spent alone (in minutes)" /
TRTCC "Total time spent during diary day providing secondary childcare for household and own nonhousehold children < 13 (in minutes)" /
TRTCCC "Total nonwork-related time respondent spent with customers, clients, and coworkers (in minutes)" /
TRTCCC_WK "Total work- and nonwork-related time respondent spent with customers, clients, and coworkers (in minutes)" /
TRTCCTOT "Total time spent during diary day providing secondary childcare for all children < 13 (in minutes)" /
TRTCHILD "Total time respondent spent with household or nonhousehold children < 18 (in minutes)" /
TRTCOC "Total time spent during diary day providing secondary childcare for nonown, nonhousehold children < 13 (in minutes)" /
TRTEC "Total time spent providing eldercare (in minutes)" /
TRTFAMILY "Total time respondent spent with family members (in minutes)" /
TRTFRIEND "Total time respondent spent with friends (in minutes)" /
TRTHH "Total time spent during diary day providing secondary childcare for household children < 13 (in minutes)" /
TRTHHFAMILY "Total time respondent spent with household family members (in minutes)" /
TRTNOCHILD "Total time respondent spent with nonown children < 18 (in minutes)" /
TRTNOHH "Total time spent during diary day providing secondary childcare for nonown household children < 13 (in minutes)" /
TRTO "Total time spent during diary day providing secondary childcare for own children < 13 (in minutes)" /
TRTOHH "Total time spent during diary day providing secondary childcare for own household children < 13 (in minutes)" /
TRTOHHCHILD "Total time respondent spent with own household children < 18 (in minutes)" /
TRTONHH "Total time spent during diary day providing secondary childcare for own nonhousehold children < 13 (in minutes)" /
TRTONHHCHILD "Total time respondent spent with own nonhousehold children < 18 (in minutes)" /
TRTSPONLY "Total time respondent spent with spouse only (in minutes)" /
TRTSPOUSE "Total time respondent spent with spouse (others may be present) (in minutes)" /
TRTUNMPART "Total time respondent spent with unmarried partner (others may be present) (in minutes)" /
TRWBMODR "Well-Being Module respondent" /
TRWERNAL "TRERNWA: allocation flag" /
TRYHHCHILD "Age of youngest household child < 18" /
TTHR "Hourly pay topcode flag" /
TTOT "Overtime amount topcode flag" /
TTWK "Weekly earnings topcode flag" /
TUABSOT "In the last seven days, did you have a job either full or part time?" /
TUBUS "Does anyone in the household own a business or a farm?" /
TUBUS1 "In the last seven days, did you do any unpaid work in the family business or farm?" /
TUBUS2OT "Do you receive payments or profits from the business?" /
TUBUSL1 "TULINENO of farm or business owner (first owner)" /
TUBUSL2 "TULINENO of farm or business owner (second owner)" /
TUBUSL3 "TULINENO of farm or business owner (third owner)" /
TUBUSL4 "TULINENO of farm or business owner (fourth owner)" /
TUCASEID "ATUS Case ID (14-digit identifier)" /
TUCC2 "Time first household child < 13 woke up" /
TUCC4 "Time last household child < 13 went to bed" /
TUCC9 "Are the non-own, non-household children you cared for in TUCC8 related to you?" /
TUDIARYDATE "Date of diary day (date about which the respondent was interviewed)" /
TUDIARYDAY "Day of the week of diary day (day of the week about which the respondent was interviewed)" /
TUDIS "Last time we spoke to someone in this household you were reported to have a disability. Does your disability prevent you from doing any kind of work for the next six months?" /
TUDIS1 "Does your disability prevent you from accepting any kind of work during the next six months?" /
TUDIS2 "Do you have a disability that prevents you from accepting any kind of work during the next six months?" /
TUECYTD "Did you provide any eldercare or assistance yesterday?" /
TUELDER "Not including financial assistance or help you provided as part of your paid job, since the first of [REF_MONTH], have you provided any care or assistance for an adult who needed help because of a condition related to aging?" /
TUELFREQ "How often did you provide this care?" /
TUELNUM "Since the first of [REF_MONTH], how many people have you provided this care to?" /
TUFNWGTP "ATUS final weight" /
TUFWK "In the last seven days did you do any work for pay or profit?" /
TUIO1MFG "Is this business or organization mainly manufacturing, retail trade, wholesale trade, or something else? (main job)" /
TUIODP1 "Last time we spoke to someone in this household, you were reported to work for (employer's name). Do you still work for (employer's name)? (main job)" /
TUIODP2 "Have the usual activities and duties of your job changed since (month of CPS interview)? (main job)" /
TUIODP3 "Last time we spoke to someone in this household, you were reported as (occupation) and your usual duties were (activities). Is this an accurate description of your current job? (main job)" /
TULAY "During the last seven days were you on layoff from your job?" /
TULAY6M "Have you been given any indication that you will be recalled to work within the next 6 months?" /
TULAYAVR "Why could you not have started a job in the last week?" /
TULAYDT "Has your employer given you a date to return to work? (to layoff job) " /
TULINENO "ATUS person line number" /
TULK "Have you been doing anything to find work during the last four weeks?" /
TULKAVR "Why could you not have started a job last week?" /
TULKDK1 "You said you have been trying to find work. How did you go about looking? (first method)" /
TULKDK2 "TULKDK1 text: (second method)" /
TULKDK3 "TULKDK1 text: (third method)" /
TULKDK4 "TULKDK1 text: (fourth method)" /
TULKM2 "What are all of the things you have done to find work during the last 4 weeks? (second method)" /
TULKM3 "TULKM2 text: (third method)" /
TULKM4 "TULKM2 text: (fourth method)" /
TULKM5 "TULKM2 text: (fifth method)" /
TULKM6 "TULKM2 text: (sixth method)" /
TULKPS1 "Can you tell me more about what you did to search for work? (first method)" /
TULKPS2 "TULKPS1 text: (second method)" /
TULKPS3 "TULKPS1 text: (third method)" /
TULKPS4 "TULKPS1 text: (fourth method)" /
TUMONTH "Month of diary day (month of day about which ATUS respondent was interviewed)" /
TURETOT "The last time we spoke to someone in this household you were reported to be retired. Are you still retired?" /
TUSPABS "In the last seven days, did your spouse or unmarried partner have a job either full or part time?" /
TUSPUSFT "Does your spouse or unmarried partner usually work 35 hours or more per week?" /
TUSPWK "In the last seven days, did your spouse or unmarried partner do any work for pay or profit?" /
TUYEAR "Year of diary day (year of day about which respondent was interviewed)" /
TU20FWGT "ATUS final weight with method used for 2020 pandemic" /
.
VALUE LABELS
TEABSRSN
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "On layoff (temporary or indefinite)"
2 "Slack work/business conditions"
3 "Waiting for a new job to begin"
4 "Vacation/personal days"
5 "Own illness/injury/medical problems"
6 "Childcare problems"
7 "Other family/personal obligation"
8 "Maternity/paternity leave"
9 "Labor dispute"
10 "Weather affected job"
11 "School/training"
12 "Civic/military duty"
13 "Does not work in the business"
14 "Other"
/
TEERNHRY
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Paid hourly"
2 "Not paid hourly"
/
TEERNPER
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Hourly"
2 "Weekly"
3 "Bi-weekly"
4 "Twice monthly"
5 "Monthly"
6 "Annually"
7 "Other"
/
TEERNRT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TEERNUOT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TEHRFTPT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Hours vary"
/
TEIO1COW
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Government, federal"
2 "Government, state"
3 "Government, local"
4 "Private, for profit"
5 "Private, nonprofit"
6 "Self-employed, incorporated"
7 "Self-employed, unincorporated"
8 "Without pay"
/
TELAYAVL
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TELAYLK
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TELFS
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Employed - at work"
2 "Employed - absent"
3 "Unemployed - on layoff"
4 "Unemployed - looking"
5 "Not in labor force"
/
TELKAVL
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TELKM1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted employer directly/interview"
2 "Contacted public employment agency"
3 "Contacted private employment agency"
4 "Contacted friends or relatives"
5 "Contacted school/university employment center"
6 "Sent out resumes/filled out applications"
7 "Checked union/professional registers"
8 "Placed or answered ads"
9 "Other active"
10 "Looked at ads"
11 "Attended job training programs/courses"
12 "Nothing"
13 "Other passive"
/
TEMJOT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TERET1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes or maybe/it depends"
2 "No"
3 "Has a job"
/
TESCHENR
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TESCHFT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Full time"
2 "Part time"
/
TESCHLVL
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "High school"
2 "College or university"
/
TESPEMPNOT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Employed"
2 "Not employed"
/
TRDPFTPT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Full time"
2 "Part time"
/
TRDTOCC1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Management occupations"
2 "Business and financial operations occupations"
3 "Computer and mathematical science occupations"
4 "Architecture and engineering occupations"
5 "Life, physical, and social science occupations"
6 "Community and social service occupations"
7 "Legal occupations"
8 "Education, training, and library occupations"
9 "Arts, design, entertainment, sports, and media occupations"
10 "Healthcare practitioner and technical occupations"
11 "Healthcare support occupations"
12 "Protective service occupations"
13 "Food preparation and serving related occupations"
14 "Building and grounds cleaning and maintenance occupations"
15 "Personal care and service occupations"
16 "Sales and related occupations"
17 "Office and administrative support occupations"
18 "Farming, fishing, and forestry occupations"
19 "Construction and extraction occupations"
20 "Installation, maintenance, and repair occupations"
21 "Production occupations"
22 "Transportation and material moving occupations"
/
TREMODR
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "Did not respond to Eating and Health Module"
1 "Responded to Eating and Health Module"
/
TRERNUPD
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "Earnings carried forward from final CPS interview"
1 "Earnings updated in ATUS"
/
TRHERNAL
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "TRERNHLY does not contain allocated information"
1 "TRERNHLY contains allocated information"
/
TRHHCHILD
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TRHOLIDAY
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "Diary day was not a holiday"
1 "Diary day was a holiday"
/
TRIMIND1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Agriculture, forestry, fishing, and hunting"
2 "Mining"
3 "Construction"
4 "Manufacturing - durable goods"
5 "Manufacturing - non-durable goods"
6 "Wholesale trade"
7 "Retail trade"
8 "Transportation and warehousing"
9 "Utilities"
10 "Information"
11 "Finance and insurance"
12 "Real estate and rental and leasing"
13 "Professional and technical services"
14 "Management, administrative and waste management services"
15 "Educational services"
16 "Health care and social services"
17 "Arts, entertainment, and recreation"
18 "Accommodation and food services"
19 "Private households"
20 "Other services, except private households"
21 "Public administration"
/
TRLVMODR
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "Respondent was eligible for the Leave module, but did not complete it."
1 "Respondent completed the leave module."
/
TRMJIND1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Agriculture, forestry, fishing, and hunting"
2 "Mining"
3 "Construction"
4 "Manufacturing"
5 "Wholesale and retail trade"
6 "Transportation and utilities"
7 "Information"
8 "Financial activities"
9 "Professional and business services"
10 "Educational and health services"
11 "Leisure and hospitality"
12 "Other services"
13 "Public administration"
/
TRMJOCC1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Management, business, and financial occupations"
2 "Professional and related occupations"
3 "Service occupations"
4 "Sales and related occupations"
5 "Office and administrative support occupations"
6 "Farming, fishing, and forestry occupations"
7 "Construction and extraction occupations"
8 "Installation, maintenance, and repair occupations"
9 "Production occupations"
10 "Transportation and material moving occupations"
/
TRMJOCGR
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Management, professional, and related occupations"
2 "Service occupations"
3 "Sales and office occupations"
4 "Farming, fishing, and forestry occupations"
5 "Construction and maintenance occupations"
6 "Production, transportation, and material moving occupations"
/
TRNHHCHILD
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TROHHCHILD
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TRSPFTPT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Full time"
2 "Part time"
3 "Hours vary"
/
TRSPPRES
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Spouse present"
2 "Unmarried partner present"
3 "No spouse or unmarried partner present"
/
TRWBMODR
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "Did not respond to Well-Being Module"
1 "Responded to the Well-Being Module"
/
TRWERNAL
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "TRERNWA does not contain allocated information"
1 "TRERNWA contains allocated information"
/
TTHR
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "Not topcoded"
1 "Topcoded"
/
TTOT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "Not topcoded"
1 "Topcoded"
/
TTWK
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
0 "Not topcoded"
1 "Topcoded"
/
TUABSOT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Retired"
4 "Disabled"
5 "Unable to work"
/
TUBUS
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TUBUS1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TUBUS2OT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TUDIARYDAY
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Sunday"
2 "Monday"
3 "Tuesday"
4 "Wednesday"
5 "Thursday"
6 "Friday"
7 "Saturday"
/
TUDIS
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Did not have a disability last time"
/
TUDIS1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TUDIS2
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TUECYTD
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TUELDER
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TUELFREQ
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Daily"
2 "Several times a week"
3 "About once a week"
4 "Several times a month"
5 "Once a month"
6 "One time"
7 "Other"
/
TUFWK
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Retired"
4 "Disabled"
5 "Unable to work"
/
TUIO1MFG
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Manufacturing"
2 "Retail trade"
3 "Wholesale trade"
4 "Something else"
/
TUIODP1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TUIODP2
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TUIODP3
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TULAY
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Retired"
4 "Disabled"
5 "Unable to work"
/
TULAY6M
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TULAYAVR
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Own temporary illness"
2 "Going to school"
3 "Other"
/
TULAYDT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
/
TULK
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Retired"
4 "Disabled"
5 "Unable to work"
/
TULKAVR
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Waiting for new job to begin"
2 "Own temporary illness"
3 "Going to school"
4 "Other"
/
TULKDK1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted employer directly/interview"
2 "Contacted public employment agency"
3 "Contacted private employment agency"
4 "Contacted friends or relatives"
5 "Contacted school/university employment center"
6 "Sent out resumes/filled out applications"
7 "Checked union/professional registers"
8 "Placed or answered ads"
9 "Other active"
10 "Looked at ads"
11 "Attended job training programs/courses"
12 "Nothing"
13 "Other passive"
/
TULKDK2
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted employer directly/interview"
2 "Contacted public employment agency"
3 "Contacted private employment agency"
4 "Contacted friends or relatives"
5 "Contacted school/university employment center"
6 "Sent out resumes/filled out applications"
7 "Checked union/professional registers"
8 "Placed or answered ads"
9 "Other active"
10 "Looked at ads"
11 "Attended job training programs/courses"
13 "Other passive"
97 "No additional job search activities"
/
TULKDK3
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted Employer Directly/Interview"
2 "Contacted Public Employment Agency"
3 "Contacted Private Employment Agency"
4 "Contacted Friends or Relatives"
5 "Contacted School/University Employment Center"
6 "Sent Out Resumes/Filled Out Applications"
7 "Check Union/Professional Registers"
8 "Placed or Answered Ads"
9 "Other Active"
10 "Looked at Ads"
11 "Attended Job Training Programs/Courses"
13 "Other Passive"
97 "No Additional Job Search Activities"
/
TULKDK4
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted Employer Directly/Interview"
2 "Contacted Public Employment Agency"
3 "Contacted Private Employment Agency"
4 "Contacted Friends or Relatives"
5 "Contacted School/University Employment Center"
6 "Sent Out Resumes/Filled Out Applications"
7 "Check Union/Professional Registers"
8 "Placed or Answered Ads"
9 "Other Active"
10 "Looked at Ads"
11 "Attended Job Training Programs/Courses"
13 "Other Passive"
97 "No Additional Job Search Activities"
/
TULKM2
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted employer directly/interview"
2 "Contacted public employment agency"
3 "Contacted private employment agency"
4 "Contacted friends or relatives"
5 "Contacted school/university employment center"
6 "Sent out resumes/filled out applications"
7 "Checked union/professional registers"
8 "Placed or answered ads"
9 "Other active"
10 "Looked at ads"
11 "Attended job training programs/courses"
13 "Other passive"
97 "No additional job search activities"
/
TULKM3
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted employer directly/interview"
2 "Contacted public employment agency"
3 "Contacted private employment agency"
4 "Contacted friends or relatives"
5 "Contacted school/university employment center"
6 "Sent out resumes/filled out applications"
7 "Check union/professional registers"
8 "Placed or answered ads"
9 "Other active"
10 "Looked at ads"
11 "Attended job training programs/courses"
13 "Other passive"
97 "No additional job search activities"
/
TULKM4
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted employer directly/interview"
2 "Contacted public employment agency"
3 "Contacted private employment agency"
4 "Contacted friends or relatives"
5 "Contacted school/university employment center"
6 "Sent out resumes/filled out applications"
7 "Check union/professional registers"
8 "Placed or answered ads"
9 "Other active"
10 "Looked at ads"
11 "Attended job training programs/courses"
13 "Other passive"
97 "No additional job search activities"
/
TULKPS1
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted employer directly/interview"
2 "Contacted public employment agency"
3 "Contacted private employment agency"
4 "Contacted friends or relatives"
5 "Contacted school/university employment center"
6 "Sent out resumes/filled out applications"
7 "Checked union/professional registers"
8 "Placed or answered ads"
9 "Other active"
10 "Looked at ads"
11 "Attended job training programs/courses"
12 "Nothing"
13 "Other passive"
97 "No more job search activities"
/
TULKPS2
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted employer directly/interview"
2 "Contacted public employment agency"
3 "Contacted private employment agency"
4 "Contacted friends or relatives"
5 "Contacted school/university employment center"
6 "Sent out resumes/filled out applications"
7 "Checked union/professional registers"
8 "Placed or answered ads"
9 "Other active"
10 "Looked at ads"
11 "Attended job training programs/courses"
13 "Other passive"
97 "No additional job search activities"
/
TULKPS3
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted Employer Directly/Interview"
2 "Contacted Public Employment Agency"
3 "Contacted Private Employment Agency"
4 "Contacted Friends or Relatives"
5 "Contacted School/University Employment Center"
6 "Sent Out Resumes/Filled Out Applications"
7 "Check Union/Professional Registers"
8 "Placed or Answered Ads"
9 "Other Active"
10 "Looked at Ads"
11 "Attended Job Training Programs/Courses"
13 "Other Passive"
97 "No Additional Job Search Activities"
/
TULKPS4
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Contacted Employer Directly/Interview"
2 "Contacted Public Employment Agency"
3 "Contacted Private Employment Agency"
4 "Contacted Friends or Relatives"
5 "Contacted School/University Employment Center"
6 "Sent Out Resumes/Filled Out Applications"
7 "Check Union/Professional Registers"
8 "Placed or Answered Ads"
9 "Other Active"
10 "Looked at Ads"
11 "Attended Job Training Programs/Courses"
13 "Other Passive"
97 "No Additional Job Search Activities"
/
TURETOT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Was not retired last time"
/
TUSPABS
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Retired"
4 "Disabled"
5 "Unable to work"
/
TUSPUSFT
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Hours vary"
4 "No longer has a job"
/
TUSPWK
-1 "Blank"
-2 "Don't Know"
-3 "Refused"
1 "Yes"
2 "No"
3 "Retired"
4 "Disabled"
5 "Unable to work"
/
.
 
CACHE.
EXECUTE.
