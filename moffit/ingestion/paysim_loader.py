import pandas as pd
from typing import Dict, Any

class PaySimLoader:
    """Loader and processor for PaySim transaction data."""

    def load_csv(self, path: str) -> pd.DataFrame:
        """
        Loads PaySim CSV data from the given path.

        Args:
            path: Path to the CSV file.

        Returns:
            A pandas DataFrame containing the raw PaySim data.
        """
        return pd.read_csv(path)

    def normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalizes the PaySim DataFrame by renaming columns and casting types.

        Args:
            df: Raw pandas DataFrame.

        Returns:
            Normalized pandas DataFrame.
        """
        # Rename columns
        rename_mapping = {
            'step': 'step',
            'type': 'tx_type',
            'amount': 'amount',
            'nameOrig': 'sender_id',
            'oldbalanceOrg': 'sender_balance_before',
            'newbalanceOrig': 'sender_balance_after',
            'nameDest': 'receiver_id',
            'oldbalanceDest': 'receiver_balance_before',
            'newbalanceDest': 'receiver_balance_after',
            'isFraud': 'is_fraud',
            'isFlaggedFraud': 'is_flagged'
        }
        df_norm = df.rename(columns=rename_mapping)

        # Parse types
        if 'step' in df_norm.columns:
            df_norm['step'] = df_norm['step'].astype(int)
        if 'amount' in df_norm.columns:
            df_norm['amount'] = df_norm['amount'].astype(float)
        if 'is_fraud' in df_norm.columns:
            df_norm['is_fraud'] = df_norm['is_fraud'].astype(bool)

        return df_norm

    def filter_by_account(self, df: pd.DataFrame, account_id: str) -> pd.DataFrame:
        """
        Filters the DataFrame for transactions involving a specific account.

        Args:
            df: Normalized pandas DataFrame.
            account_id: The account ID to filter by.

        Returns:
            A pandas DataFrame containing only rows where the account is sender or receiver.
        """
        return df[(df['sender_id'] == account_id) | (df['receiver_id'] == account_id)].copy()

    def filter_by_timerange(self, df: pd.DataFrame, start_step: int, end_step: int) -> pd.DataFrame:
        """
        Filters the DataFrame for transactions within a specific time range (inclusive).

        Args:
            df: Normalized pandas DataFrame.
            start_step: The starting step.
            end_step: The ending step.

        Returns:
            A pandas DataFrame containing transactions within the time range.
        """
        return df[(df['step'] >= start_step) & (df['step'] <= end_step)].copy()

    def get_account_history(self, df: pd.DataFrame, account_id: str) -> Dict[str, Any]:
        """
        Retrieves the transaction history and statistics for a specific account.

        Args:
            df: Normalized pandas DataFrame.
            account_id: The account ID to get history for.

        Returns:
            A dictionary containing:
                - sent: DataFrame of transactions sent by the account
                - received: DataFrame of transactions received by the account
                - total_sent: Float sum of amounts sent
                - total_received: Float sum of amounts received
                - tx_count: Integer total number of transactions involving the account
        """
        account_txs = self.filter_by_account(df, account_id)

        sent_df = account_txs[account_txs['sender_id'] == account_id].copy()
        received_df = account_txs[account_txs['receiver_id'] == account_id].copy()

        total_sent = float(sent_df['amount'].sum())
        total_received = float(received_df['amount'].sum())
        tx_count = len(account_txs)

        return {
            'sent': sent_df,
            'received': received_df,
            'total_sent': total_sent,
            'total_received': total_received,
            'tx_count': tx_count
        }
