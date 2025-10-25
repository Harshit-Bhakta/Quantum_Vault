// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title DataVault
 * @dev A simple contract to store encrypted data payloads.
 * It is "crypto-agnostic," meaning it just stores bytes without
 * knowing the encryption scheme used.
 */
contract DataVault {
    // A struct to hold the two parts of our encrypted payload
    struct EncryptedData {
        bytes kyberCiphertext; // The encapsulated AES key (the small locked box)
        bytes aesCiphertext;   // The AES-encrypted data (the big locked chest)
    }

    // Mapping from an ID to the stored data
    mapping(uint256 => EncryptedData) public records;
    uint256 public recordCount;

    // Event to announce that new data has been stored
    event DataStored(uint256 indexed recordId, address indexed owner, address indexed recipient);

    /**
     * @dev Stores a new encrypted payload on the blockchain.
     * @param _recipient The address of the user who can decrypt this data.
     * @param _kyberCiphertext The Kyber-encapsulated shared secret.
     * @param _aesCiphertext The AES-encrypted main data.
     */
    function storeData(
        address _recipient,
        bytes calldata _kyberCiphertext,
        bytes calldata _aesCiphertext
    ) public {
        recordCount++;
        records[recordCount] = EncryptedData({
            kyberCiphertext: _kyberCiphertext,
            aesCiphertext: _aesCiphertext
        });

        // Emit an event so off-chain applications can easily find data intended for them
        emit DataStored(recordCount, msg.sender, _recipient);
    }

    /**
     * @dev Retrieves encrypted data for a specific record ID.
     * @param _recordId The ID of the record to retrieve.
     * @return kyberCiphertext The Kyber-encapsulated key.
     * @return aesCiphertext The AES-encrypted data.
     */
    function getData(uint256 _recordId) public view returns (bytes memory kyberCiphertext, bytes memory aesCiphertext) {
        require(_recordId > 0 && _recordId <= recordCount, "Invalid record ID");
        EncryptedData memory data = records[_recordId];
        return (data.kyberCiphertext, data.aesCiphertext);
    }

    /**
     * @dev Returns the total number of records stored.
     */
    function getRecordCount() public view returns (uint256) {
        return recordCount;
    }
}