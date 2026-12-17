// Builds the free Google Form that receives theories for "Check my theory", with its answers going
// to a private Google Sheet in the Drive of whoever runs it. Nothing here is public until that
// person publishes the form; the Sheet stays private to them and whoever they share it with.
//
// To use: open https://script.google.com, make a new project, paste this file, choose
// buildTheoryForm and press Run, then allow access when Google asks. The log prints the form's
// public link (for theory-checks/intake.yaml) and the private Sheet's link.
//
// The question titles below are what `python3 -m verify.theory_checks from-csv` reads. Keep them
// in step with QUESTIONS in verify/theory_checks.py.

function buildTheoryForm() {
  var form = FormApp.create('TOE Atlas: send a theory');
  form.setDescription(
    'Send a theory to the TOE Atlas for an honest verdict: ruled out, not testable yet, or worth testing. ' +
    'Nothing you send is shown anywhere until it is reviewed. Reviews run every 6 hours; each verdict then ' +
    'goes on top of https://toeatlas.si/checks.html under the name you choose. ' +
    'This is an automated check by several AI models, not peer review.');
  form.setCollectEmail(false);
  form.setAllowResponseEdits(false);
  form.setConfirmationMessage(
    'Thank you. Your theory stays private until it is reviewed. When it is, it appears on top of ' +
    'https://toeatlas.si/checks.html under the name you chose.');

  var short = function (n) { return FormApp.createTextValidation().requireTextLengthLessThanOrEqualTo(n).build(); };
  var long = function (n) { return FormApp.createParagraphTextValidation().requireTextLengthLessThanOrEqualTo(n).build(); };

  form.addTextItem().setTitle('Title').setRequired(true).setValidation(short(140));
  form.addTextItem().setTitle('Name to show')
    .setHelpText('Shown on your theory and in the list. Any name you like: your real name, a made-up name or a social handle.')
    .setRequired(true).setValidation(short(60));
  form.addParagraphTextItem().setTitle('Your theory')
    .setHelpText('Plain text, up to 3,000 characters.').setRequired(true).setValidation(long(3000));
  form.addParagraphTextItem().setTitle('What observation would show it wrong?')
    .setHelpText('A theory that nothing could refute cannot be tested.').setRequired(true).setValidation(long(1500));
  form.addCheckboxItem().setTitle('Areas')
    .setChoiceValues(['gravity', 'spacetime', 'quantum', 'particles', 'cosmology', 'other']).setRequired(true);
  form.addParagraphTextItem().setTitle('Pieces from the atlas catalog (optional)')
    .setHelpText('Ids from https://github.com/sajjaddadashpour/consequence-atlas/blob/main/bench/ingredients/catalog.yaml, one per line, e.g. i.gravity.gr');
  form.addParagraphTextItem().setTitle('Predictions (optional)')
    .setHelpText('One per line as quantity: value, using the quantities in theory-checks/submission-template.yaml. Leave out any your theory does not say.');
  form.addTextItem().setTitle('Which AI helped, if any (optional)');
  form.addTextItem().setTitle('Link to a longer write-up (optional)')
    .setValidation(FormApp.createTextValidation().requireTextIsUrl().build());
  form.addTextItem().setTitle('Email for follow-up (optional)')
    .setHelpText('Only used to follow up about this theory. Never shown, shared or sold. Write to us to have it removed.')
    .setValidation(FormApp.createTextValidation().requireTextIsEmail().build());
  form.addCheckboxItem().setTitle('Consent')
    .setChoiceValues([
      'Publish it under CC BY 4.0 once it is reviewed',
      'I understand this is an automated check by AI models, not peer review'])
    .setValidation(FormApp.createCheckboxValidation().requireSelectExactly(2).build())
    .setRequired(true);

  var sheet = SpreadsheetApp.create('TOE Atlas: theories sent in (private)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());

  Logger.log('Public form link (put this in theory-checks/intake.yaml): ' + form.getPublishedUrl());
  Logger.log('Form editor: ' + form.getEditUrl());
  Logger.log('Private answers Sheet: ' + sheet.getUrl());
}
