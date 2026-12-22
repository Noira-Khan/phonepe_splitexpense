/**
 * One-click setup of both Google Forms.
 * 1. Go to script.google.com, click New project.
 * 2. Delete the sample code, paste ALL of this file, click Save.
 * 3. Choose the function createForms in the toolbar and click Run. Approve the permissions (Forms, Drive, Sheets).
 * 4. Open View > Logs (or Execution log). It prints 4 links: the survey (share this), the survey edit link, the sign-up form (share this) and the sign-up edit link.
 * Responses go into a Google Sheet created for each form. Nothing asks for names, emails or sign-in on the survey.
 */
function createForms() {
  var s = FormApp.create('How groups settle shared expenses (6 minutes)');
  s.setDescription('This is a student project. We do not ask for names, UPI IDs, phone numbers or screenshots. Please do not mention names of people in your group.');
  s.setCollectEmail(false);
  s.setLimitOneResponsePerUser(false);
  s.setShowLinkToRespondAgain(false);

  var q1 = s.addMultipleChoiceItem().setTitle('Q1. In the last 3 months, did you share an expense with a group?').setRequired(true);
  q1.setChoices([q1.createChoice('Yes', FormApp.PageNavigationType.CONTINUE), q1.createChoice('No', FormApp.PageNavigationType.SUBMIT)]);

  mc(s, 'Q2. Think of the most recent one. What kind of group was it?', ['Trip', 'Flatmates', 'Couple', 'Colleagues', 'Family', 'Friends']);
  mc(s, 'Q3a. How many people?', ['2', '3-4', '5-8', '9 or more']);
  mc(s, 'Q3b. Roughly how much in total?', ['Under 2,000 rupees', '2,000 to 10,000 rupees', '10,000 to 50,000 rupees', 'Over 50,000 rupees']);
  mc(s, 'Q4. Who paid?', ['I paid all', 'I paid part', 'Someone else paid']);
  mc(s, 'Q5. Where was it recorded?', ['PhonePe Split Expense', 'Another app', 'Notes or chat', 'Not recorded']);
  mc(s, 'Q6. Where does it stand today?', ['Fully settled', 'Partly settled', 'Not settled']);
  mc(s, 'Q7. If settled, how long did it take? (skip if not settled)', ['Same day', 'Within 7 days', '1 to 4 weeks', 'Over a month'], false);
  cb(s, 'Q8. How did the money move? (tick all that apply)', ["In PhonePe's split flow", 'Paid on UPI outside the split and marked as received', 'Paid on UPI outside the split and not marked', 'Cash', 'Waived']);
  mc(s, 'Q9. If still open, what is the main reason? (skip if settled)', ['Awkward to ask', 'Unsure the balance is right', 'Waiting for trip or month end', 'Small amount', 'Forgot', 'Disagreement', 'Waiting for someone else to go first', 'Other'], false);
  s.addScaleItem().setTitle('Q10a. How much do you trust the balance you see?').setBounds(1, 5).setLabels('Not at all', 'Completely').setRequired(true);
  cb(s, 'Q10b. What do you check? (tick all that apply)', ['Amounts', 'Who took part', 'The split', 'Nothing']);
  cb(s, 'Q11. What did you say to the group about it? (tick all that apply)', ['Messaged', 'Said in person', 'Joked', 'Nothing']);
  s.addParagraphTextItem().setTitle('Q12. What would make settling happen sooner for you? (no names please)').setRequired(false);
  s.addParagraphTextItem().setTitle('Q13. In a sentence or two: what happened between that expense being added and today, and what did you say or not say to the group? (no names please)').setRequired(true);
  s.setConfirmationMessage('Thank you. If you would like to try a small tool for 20 minutes, use the sign-up link you were sent.');

  var ssS = SpreadsheetApp.create('Survey responses (PhonePe project)');
  s.setDestination(FormApp.DestinationType.SPREADSHEET, ssS.getId());

  var f = FormApp.create('Try a small tool for 20 minutes (separate from the survey)');
  f.setDescription('A student project on how groups settle shared expenses. You would try a small tool on a real recent shared expense, for 20 minutes. Please give a first name or a WhatsApp number, and when you are free. Do not share anyone else\'s name or any UPI details.');
  f.setCollectEmail(false);
  f.setLimitOneResponsePerUser(false);
  f.addTextItem().setTitle('Your first name').setRequired(true);
  f.addTextItem().setTitle('WhatsApp number or Instagram handle to reach you').setRequired(true);
  f.addParagraphTextItem().setTitle('Evenings you are free between Jan 5 and Jan 7 (around 7 PM)').setRequired(true);
  var ssF = SpreadsheetApp.create('Chat sign-ups (private, PhonePe project)');
  f.setDestination(FormApp.DestinationType.SPREADSHEET, ssF.getId());

  Logger.log('SURVEY (share this): ' + s.getPublishedUrl());
  Logger.log('SURVEY edit link: ' + s.getEditUrl());
  Logger.log('SIGN-UP (share this): ' + f.getPublishedUrl());
  Logger.log('SIGN-UP edit link: ' + f.getEditUrl());
}

function mc(form, title, choices, required) {
  form.addMultipleChoiceItem().setTitle(title).setChoiceValues(choices).setRequired(required !== false);
}
function cb(form, title, choices) {
  form.addCheckboxItem().setTitle(title).setChoiceValues(choices).setRequired(false);
}
