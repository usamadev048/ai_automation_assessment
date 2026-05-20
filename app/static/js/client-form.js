document.getElementById('is_married')?.addEventListener('change', function () {
  document.getElementById('client2-section').style.display = this.checked ? 'block' : 'none';
});

document.getElementById('add-deductible')?.addEventListener('click', function () {
  const row = document.createElement('div');
  row.className = 'deductible-row';
  row.innerHTML = `
    <input type="number" name="deductible[]" step="0.01" min="0" placeholder="Amount">
    <button type="button" class="btn-remove" onclick="this.parentElement.remove()">×</button>
  `;
  document.getElementById('deductibles-list').appendChild(row);
});

document.getElementById('add-account')?.addEventListener('click', function () {
  const row = document.createElement('div');
  row.className = 'account-row';
  row.innerHTML = `
    <select name="acct_owner[]">
      <option value="client1">Client 1</option>
      <option value="client2">Client 2</option>
      <option value="joint">Joint</option>
    </select>
    <select name="acct_category[]">
      <option value="retirement">Retirement</option>
      <option value="non_retirement">Non-Retirement</option>
      <option value="liability">Liability</option>
    </select>
    <input type="text" name="acct_type[]" placeholder="Type (IRA, Roth IRA...)">
    <input type="text" name="acct_label[]" placeholder="Label">
    <input type="text" name="acct_last_four[]" placeholder="Last 4" maxlength="4">
    <input type="number" name="acct_interest_rate[]" step="0.001" placeholder="Rate %">
    <button type="button" class="btn-remove" onclick="this.closest('.account-row').remove()">×</button>
  `;
  document.getElementById('accounts-container').appendChild(row);
});
